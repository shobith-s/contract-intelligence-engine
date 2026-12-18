"""Offline evaluation runner for benchmarking retrieval and Q&A on dev/test splits."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path

from contract_engine.config import get_settings
from contract_engine.generation import GroqClient, answer_question
from contract_engine.ingestion import parse_pdf
from contract_engine.retrieval import BM25Retriever, chunk_document
from contract_engine.schemas import EvalQuestion, RetrievedChunk

_WS_RE = re.compile(r"\s+")
_WORD_RE = re.compile(r"[a-z0-9]+")


def _norm(text: str) -> str:
    return _WS_RE.sub(" ", text).strip().lower()


def is_gold_retrieved(gold_clauses: list[str], retrieved: list[RetrievedChunk]) -> bool:
    """Return True if any gold clause is matched in the retrieved chunks."""
    if not gold_clauses:
        return False
    combined_chunks = [_norm(item.chunk.text) for item in retrieved]
    for gold in gold_clauses:
        g_norm = _norm(gold)
        if not g_norm:
            continue
        if any(g_norm in chunk_txt for chunk_txt in combined_chunks):
            return True
        # Fallback for minor PDF line-wrap / boundary splits: >=70% token overlap
        g_words = set(_WORD_RE.findall(g_norm))
        if len(g_words) >= 5:
            for chunk_txt in combined_chunks:
                c_words = set(_WORD_RE.findall(chunk_txt))
                if len(g_words & c_words) / len(g_words) >= 0.70:
                    return True
    return False


def _git_sha() -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        return out.strip()
    except Exception:
        return "unknown"


def _p95(values: list[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, int(0.95 * len(ordered)))
    return ordered[idx]


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Contract Intelligence Engine evaluation.")
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--chunk-size", type=int, default=1200)
    parser.add_argument("--overlap", type=int, default=200)
    parser.add_argument("--sleep", type=float, default=1.0, help="Seconds between LLM calls")
    parser.add_argument("--tag", type=str, default="baseline-bm25")
    args = parser.parse_args()

    settings = get_settings()
    dataset_path = settings.eval_dir / "datasets" / "cuad_eval.json"
    raw_items = json.loads(dataset_path.read_text(encoding="utf-8"))
    questions = [EvalQuestion(**item) for item in raw_items if item["split"] == args.split]

    if not questions:
        raise RuntimeError(f"No questions found for split='{args.split}' in {dataset_path}")

    llm = GroqClient(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        timeout_seconds=settings.llm_timeout_seconds,
        max_retries=settings.llm_max_retries,
    )

    # Parse and index each contract once
    retrievers: dict[str, BM25Retriever] = {}
    for cid in sorted({q.contract_id for q in questions}):
        pdf_path = settings.data_dir / "contracts" / f"{cid}.pdf"
        doc = parse_pdf(pdf_path)
        chunks = chunk_document(doc, chunk_size=args.chunk_size, overlap=args.overlap)
        retrievers[cid] = BM25Retriever(chunks)

    answerable_total = 0
    recall_hits = 0
    false_refusals = 0
    unanswerable_total = 0
    unanswerable_refused = 0
    answered_with_citation = 0
    answered_total = 0
    latencies: list[float] = []
    prompt_tokens = 0
    completion_tokens = 0

    for idx, q in enumerate(questions, start=1):
        retriever = retrievers[q.contract_id]
        retrieved = retriever.retrieve(q.question, top_k=args.top_k)

        if q.is_answerable:
            answerable_total += 1
            if is_gold_retrieved(q.gold_clauses, retrieved):
                recall_hits += 1
        else:
            unanswerable_total += 1

        resp, usage = answer_question(q.question, retriever=retriever, llm=llm, top_k=args.top_k)
        prompt_tokens += usage["prompt_tokens"]
        completion_tokens += usage["completion_tokens"]
        if resp.latency_ms is not None:
            latencies.append(resp.latency_ms)

        if q.is_answerable and resp.is_not_found:
            false_refusals += 1
        elif not q.is_answerable and resp.is_not_found:
            unanswerable_refused += 1

        if not resp.is_not_found:
            answered_total += 1
            if resp.citations:
                answered_with_citation += 1

        status = "NOT_FOUND" if resp.is_not_found else f"CITED({len(resp.citations)})"
        print(f"[{idx}/{len(questions)}] {q.id} ({q.category}): {status} | {resp.latency_ms:.0f}ms")
        if args.sleep > 0 and idx < len(questions):
            time.sleep(args.sleep)

    metrics = {
        "recall_at_5": round(recall_hits / max(1, answerable_total), 4),
        "unanswerable_refusal_rate": round(
            unanswerable_refused / max(1, unanswerable_total), 4
        ),
        "false_refusal_rate": round(false_refusals / max(1, answerable_total), 4),
        "citation_presence_rate": round(answered_with_citation / max(1, answered_total), 4),
        "p95_latency_ms": round(_p95(latencies), 1),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
    }

    record = {
        "timestamp": datetime.now(UTC).isoformat(),
        "git_sha": _git_sha(),
        "tag": args.tag,
        "split": args.split,
        "config": {
            "retriever": "bm25",
            "chunk_size": args.chunk_size,
            "overlap": args.overlap,
            "top_k": args.top_k,
            "model": settings.groq_model,
        },
        "counts": {
            "total": len(questions),
            "answerable": answerable_total,
            "unanswerable": unanswerable_total,
        },
        "metrics": metrics,
    }

    log_path = Path(settings.eval_dir) / "experiments.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    print("\n=== Evaluation Summary ===")
    print(json.dumps(metrics, indent=2))
    print(f"Logged experiment to {log_path}")


if __name__ == "__main__":
    main()
