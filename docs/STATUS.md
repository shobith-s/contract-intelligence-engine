# Project Status

Living summary of what the **Contract Intelligence Engine** can do today, what has been verified, and what comes next.

---

## Current Stage: Piece 4 Complete (Hybrid Retrieval & Cross-Reference Expansion)

### What the System Can Do Right Now
- **Configuration & Contracts:** Loads typed settings from `.env` (`config.py`) and enforces strict Pydantic data models (`ParsedPage`, `ParsedDocument`, `TextChunk`, `RetrievedChunk`, `Citation`, `QueryResponse`, `EvalQuestion`).
- **Evaluation Dataset:** Includes 8 public CUAD v1 commercial contract PDFs and a 56-question benchmark (`eval/datasets/cuad_eval.json`) split into contract-disjoint `dev` (28) and `test` (28) sets, including 16 unanswerable questions.
- **PDF Ingestion (R1):** Parses text-based PDFs using `pypdf`, preserving 1-indexed page numbers, normalized text, empty-page flags, and candidate section headings.
- **Hybrid Retrieval & Cross-Reference Expansion (R5):**
  - Expands plain-English queries with commercial contract terminology (`query_expander.py`).
  - Fuses BM25 + pure-Python char n-gram TF-IDF cosine similarity via Reciprocal Rank Fusion (RRF) with a Page-1 preamble boost (`hybrid_retriever.py`).
  - Scans top-k chunks for explicit section/article references and pulls referenced sections into context (`cross_ref.py`).
- **Grounded Q&A (R2, R3):** Calls Groq (`openai/gpt-oss-20b`) with retry/backoff and maps returned `chunk_id`s back to verified page numbers.

### Experiment Progression (`dev` split, 28 questions)
| Experiment | Recall@5 | False Refusal | Unanswerable Refusal | P95 Latency |
| :--- | :--- | :--- | :--- | :--- |
| `baseline-bm25` | 55.0% | 50.0% | 75.0% | 1.49 s |
| `bm25-expanded` (retrieval only) | 90.0% | — | — | — |
| `hybrid` (retrieval only) | 95.0% | — | — | — |
| `hybrid-crossref` (end-to-end) | **100.0%** | **0.0%** | 37.5% | **1.78 s** |
| **PRD Target** | **≥ 85%** | **≤ 10%** | **≥ 80%** | **< 10 s** |

### Verified Checks
- `ruff check .` — passing
- `pytest` — 14 tests passing (`tests/test_schemas.py`, `tests/test_pdf_parser.py`, `tests/test_retrieval.py`, `tests/test_qa_pipeline.py`)
- `eval/experiments.jsonl` — all 5 runs logged with git SHA, config, and metrics

---

## Next Stage: Piece 5 — Grounding & Refusal Gate (`R4`)

### Goal
Push `unanswerable_refusal_rate` from `37.5%` to `≥ 80%` (without hurting `0.0%` false refusal or `100.0%` Recall@5) by adding:
1. Retrieval confidence / evidence sufficiency checks.
2. Post-generation citation verification (verifying that cited `clause_text` actually exists verbatim/fuzzy-matched in the retrieved chunk and supports the claim).

---

## Milestone Roadmap
- [x] **Piece 1:** Repo setup, ADRs, CUAD sample contracts, 56-question dev/test eval set
- [x] **Piece 2:** Pure-Python PDF parser (`pypdf`) + parsed output inspection
- [x] **Piece 3:** Baseline RAG pipeline (chunking, BM25 baseline retriever, Groq client) + baseline eval
- [x] **Piece 4:** Retrieval & cross-reference experiments (hybrid RRF + R5 cross-ref expansion)
- [ ] **Piece 5:** Grounding & refusal gate (`"not found"` for R4)
- [ ] **Piece 6:** FastAPI service, simple web UI (R6), full test suite, and Docker
