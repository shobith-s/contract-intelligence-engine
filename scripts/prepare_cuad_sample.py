"""Download CUAD v1 and build a contract-disjoint dev/test evaluation dataset.

CUAD v1 is licensed under CC BY 4.0 by The Atticus Project (Zenodo record 4595826).
This script downloads the archive into data/raw/ (gitignored), extracts 8 sample
PDFs into data/contracts/, and builds eval/datasets/cuad_eval.json validated
against the EvalQuestion schema.
"""

from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

import httpx

from contract_engine.config import get_settings
from contract_engine.schemas import EvalQuestion

CUAD_ZIP_URL = "https://zenodo.org/records/4595826/files/CUAD_v1.zip?download=1"

# Map CUAD question substrings to our PRD core question categories
CATEGORY_MAP: list[tuple[str, str, str]] = [
    ("Parties", "parties", "Who are the parties to this agreement?"),
    ("Effective Date", "effective_date", "When does the agreement take effect?"),
    ("Expiration Date", "expiration_date", "When does the agreement expire?"),
    ("Renewal Term", "auto_renewal", "Does the agreement renew automatically, and on what terms?"),
    (
        "Termination For Convenience",
        "termination",
        "How can a party terminate the agreement for convenience?",
    ),
    ("Cap On Liability", "liability_cap", "What is the limit or cap on liability?"),
    ("Uncapped Liability", "liability_exceptions", "What are the exceptions to the liability cap?"),
    ("Governing Law", "governing_law", "Which law governs the agreement?"),
    ("Anti-Assignment", "assignment", "Can the agreement be assigned to another party?"),
    (
        "Non-Compete",
        "non_compete",
        "Is there a non-compete obligation in this agreement?",
    ),
    (
        "Exclusivity",
        "exclusivity",
        "Is there an exclusivity obligation in this agreement?",
    ),
]


def download_cuad_zip(dest: Path) -> None:
    """Stream-download CUAD_v1.zip if not already cached locally."""
    if dest.exists() and dest.stat().st_size > 100_000_000:
        print(f"Using cached archive: {dest}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading CUAD_v1.zip (~106 MB) from Zenodo to {dest} ...")
    with httpx.stream("GET", CUAD_ZIP_URL, follow_redirects=True, timeout=120.0) as resp:
        resp.raise_for_status()
        with dest.open("wb") as f:
            for chunk in resp.iter_bytes(chunk_size=1024 * 1024):
                f.write(chunk)
    print("Download complete.")


def match_category(cuad_question: str) -> tuple[str, str] | None:
    """Return (category_key, clean_question) if CUAD question matches our core list."""
    for needle, key, clean_q in CATEGORY_MAP:
        if f'"{needle}"' in cuad_question or needle.lower() in cuad_question.lower():
            return key, clean_q
    return None


def main() -> None:
    settings = get_settings()
    raw_zip = settings.data_dir / "raw" / "CUAD_v1.zip"
    contracts_dir = settings.data_dir / "contracts"
    eval_path = settings.eval_dir / "datasets" / "cuad_eval.json"

    download_cuad_zip(raw_zip)

    with zipfile.ZipFile(raw_zip, "r") as zf:
        # Index available PDFs by stem
        pdf_members: dict[str, str] = {}
        for name in zf.namelist():
            if "full_contract_pdf/" in name and name.lower().endswith(".pdf"):
                stem = Path(name).stem
                pdf_members[stem] = name

        json_candidates = [n for n in zf.namelist() if n.endswith("CUAD_v1.json")]
        if not json_candidates:
            raise FileNotFoundError("CUAD_v1.json not found inside CUAD_v1.zip")
        cuad_data = json.loads(zf.read(json_candidates[0]))

        # Score each contract by how many core answerable + unanswerable items it has
        candidates: list[tuple[int, str, list[dict]]] = []
        for entry in cuad_data["data"]:
            title = entry["title"]
            if title not in pdf_members:
                continue
            qas = entry["paragraphs"][0]["qas"]
            matched_ans = 0
            matched_unans = 0
            for qa in qas:
                if match_category(qa["question"]) is None:
                    continue
                if qa.get("is_impossible", False) or not qa.get("answers"):
                    matched_unans += 1
                else:
                    matched_ans += 1
            if matched_ans >= 5 and matched_unans >= 2:
                candidates.append((matched_ans, title, qas))

        # Sort deterministically: richest contracts first, tie-break by title
        candidates.sort(key=lambda item: (-item[0], item[1]))
        selected = candidates[:8]
        if len(selected) < 8:
            raise RuntimeError(f"Expected at least 8 matching contracts, found {len(selected)}")

        contracts_dir.mkdir(parents=True, exist_ok=True)
        eval_questions: list[EvalQuestion] = []
        q_counter = 1

        for idx, (_, title, qas) in enumerate(selected):
            split = "dev" if idx < 4 else "test"
            pdf_member = pdf_members[title]
            out_pdf = contracts_dir / f"{title}.pdf"
            with zf.open(pdf_member) as src, out_pdf.open("wb") as dst:
                shutil.copyfileobj(src, dst)

            answerable_added = 0
            unanswerable_added = 0
            for qa in qas:
                matched = match_category(qa["question"])
                if matched is None:
                    continue
                cat_key, clean_q = matched
                is_impossible = qa.get("is_impossible", False) or not qa.get("answers")

                if not is_impossible and answerable_added < 5:
                    gold_clauses = [a["text"].strip() for a in qa["answers"] if a["text"].strip()]
                    if not gold_clauses:
                        continue
                    eval_questions.append(
                        EvalQuestion(
                            id=f"cuad-{q_counter:03d}",
                            contract_id=title,
                            split=split,
                            question=clean_q,
                            is_answerable=True,
                            expected_answer=gold_clauses[0],
                            gold_clauses=gold_clauses,
                            category=cat_key,
                        )
                    )
                    q_counter += 1
                    answerable_added += 1
                elif is_impossible and unanswerable_added < 2:
                    eval_questions.append(
                        EvalQuestion(
                            id=f"cuad-{q_counter:03d}",
                            contract_id=title,
                            split=split,
                            question=clean_q,
                            is_answerable=False,
                            expected_answer=None,
                            gold_clauses=[],
                            category=cat_key,
                        )
                    )
                    q_counter += 1
                    unanswerable_added += 1

    eval_path.parent.mkdir(parents=True, exist_ok=True)
    eval_path.write_text(
        json.dumps([q.model_dump() for q in eval_questions], indent=2),
        encoding="utf-8",
    )

    dev_count = sum(1 for q in eval_questions if q.split == "dev")
    test_count = sum(1 for q in eval_questions if q.split == "test")
    unans_count = sum(1 for q in eval_questions if not q.is_answerable)
    print(f"Saved {len(selected)} PDFs to {contracts_dir}")
    print(
        f"Saved {len(eval_questions)} questions to {eval_path} "
        f"(dev={dev_count}, test={test_count}, unanswerable={unans_count})"
    )


if __name__ == "__main__":
    main()
