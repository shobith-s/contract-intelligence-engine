"""Baseline single-contract Q&A pipeline combining retrieval and grounded generation."""

from __future__ import annotations

import json
import re

from contract_engine.generation.groq_client import GroqClient
from contract_engine.retrieval.bm25_retriever import BM25Retriever
from contract_engine.schemas import Citation, QueryResponse, RetrievedChunk

_SYSTEM_PROMPT = """You are a careful contract analysis assistant.
Answer the user's question using ONLY the provided contract excerpts.
Rules:
1. If the excerpts do not contain enough evidence to answer, set "is_not_found" to true,
   set "answer" to "Not found in the provided contract.", and set "citations" to [].
2. Otherwise, give a concise, direct answer and cite the exact supporting clause text
   copied verbatim from the excerpts, referencing each excerpt's "chunk_id".
3. Always respond with valid JSON matching this schema:
{
  "answer": "string",
  "is_not_found": false,
  "citations": [
    {"chunk_id": "string", "clause_text": "exact quote from that chunk"}
  ]
}"""


def _format_context(retrieved: list[RetrievedChunk]) -> str:
    blocks: list[str] = []
    for item in retrieved:
        c = item.chunk
        sec = c.section_title or "Unknown Section"
        blocks.append(
            f"[chunk_id={c.chunk_id} | page={c.page_number} | section={sec}]\n{c.text}"
        )
    return "\n\n---\n\n".join(blocks)


def _parse_json_payload(raw: str) -> dict:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL).strip()
    return json.loads(cleaned)


def answer_question(
    question: str,
    retriever: BM25Retriever,
    llm: GroqClient,
    top_k: int = 5,
) -> tuple[QueryResponse, dict[str, int]]:
    """Retrieve top-k chunks and generate a grounded QueryResponse with token stats."""
    retrieved = retriever.retrieve(question, top_k=top_k)
    if not retrieved:
        return (
            QueryResponse(
                question=question,
                answer="Not found in the provided contract.",
                is_not_found=True,
                citations=[],
                latency_ms=0.0,
            ),
            {"prompt_tokens": 0, "completion_tokens": 0},
        )

    chunk_map = {item.chunk.chunk_id: item.chunk for item in retrieved}
    context = _format_context(retrieved)
    user_prompt = f"Contract Excerpts:\n{context}\n\nQuestion: {question}"

    result = llm.complete(system_prompt=_SYSTEM_PROMPT, user_prompt=user_prompt, json_mode=True)
    token_usage = {
        "prompt_tokens": result.prompt_tokens,
        "completion_tokens": result.completion_tokens,
    }

    try:
        payload = _parse_json_payload(result.content)
    except json.JSONDecodeError:
        return (
            QueryResponse(
                question=question,
                answer="Not found in the provided contract.",
                is_not_found=True,
                citations=[],
                latency_ms=result.latency_ms,
            ),
            token_usage,
        )

    is_not_found = bool(payload.get("is_not_found", False))
    raw_citations = payload.get("citations") or []
    citations: list[Citation] = []
    for item in raw_citations:
        if not isinstance(item, dict):
            continue
        cid = str(item.get("chunk_id", ""))
        quote = str(item.get("clause_text", "")).strip()
        chunk = chunk_map.get(cid)
        if chunk is not None and quote:
            citations.append(
                Citation(
                    clause_text=quote,
                    page_number=chunk.page_number,
                    section_title=chunk.section_title,
                )
            )

    answer = str(payload.get("answer", "")).strip() or "Not found in the provided contract."
    if is_not_found:
        citations = []

    return (
        QueryResponse(
            question=question,
            answer=answer,
            is_not_found=is_not_found,
            citations=citations,
            latency_ms=result.latency_ms,
        ),
        token_usage,
    )
