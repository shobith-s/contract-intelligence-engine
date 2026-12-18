# Project Status

Living summary of what the **Contract Intelligence Engine** can do today, what has been verified, and what comes next.

---

## Current Stage: Piece 3 Complete (Baseline RAG with Citations)

### What the System Can Do Right Now
- **Configuration & Contracts:** Loads typed settings from `.env` (`config.py`) and enforces strict Pydantic data models (`ParsedPage`, `ParsedDocument`, `TextChunk`, `RetrievedChunk`, `Citation`, `QueryResponse`, `EvalQuestion`).
- **Evaluation Dataset:** Includes 8 public CUAD v1 commercial contract PDFs and a 56-question benchmark (`eval/datasets/cuad_eval.json`) split into contract-disjoint `dev` (28) and `test` (28) sets, including 16 unanswerable questions.
- **PDF Ingestion (R1 foundation):** Parses text-based PDFs using `pypdf`, preserving 1-indexed page numbers, normalized text, empty-page flags, and candidate section headings.
- **Baseline Q&A with Citations (R2, R3):**
  - Splits contracts into page-aware overlapping chunks (~1,200 chars, 200-char overlap).
  - Retrieves top-5 chunks using pure-Python BM25 (`rank-bm25`).
  - Calls Groq (`openai/gpt-oss-20b`) with exponential backoff on `429` rate limits and maps returned `chunk_id`s back to verified page numbers.

### Baseline Benchmark (`dev` split, 28 questions, `baseline-bm25`)
| Metric | Baseline | PRD Target |
| :--- | :--- | :--- |
| Recall@5 | **55.0%** | ≥ 85% |
| Unanswerable Refusal Rate | **75.0%** | ≥ 80% |
| False Refusal Rate | **50.0%** | ≤ 10% |
| Citation Presence Rate | **100.0%** | ≥ 90% (hand-checked) |
| P95 Latency | **1.49 s** | < 10 s |

### Verified Checks
- `ruff check .` — passing
- `pytest` — 11 tests passing (`tests/test_schemas.py`, `tests/test_pdf_parser.py`, `tests/test_retrieval.py`, `tests/test_qa_pipeline.py`)
- `eval/run_eval.py --split dev --tag baseline-bm25` — logged to `eval/experiments.jsonl`

---

## Next Stage: Piece 4 — Retrieval & Cross-Reference Experiments

### Goal
Close the `55% → ≥85%` Recall@5 gap and `50% → ≤10%` false-refusal gap by testing hybrid retrieval (BM25 + dense/TF-IDF/embedding search), chunking/metadata improvements, and cross-reference/exception expansion (`R5`), logging each experiment to `eval/experiments.jsonl`.

---

## Milestone Roadmap
- [x] **Piece 1:** Repo setup, ADRs, CUAD sample contracts, 56-question dev/test eval set
- [x] **Piece 2:** Pure-Python PDF parser (`pypdf`) + parsed output inspection
- [x] **Piece 3:** Baseline RAG pipeline (chunking, BM25 baseline retriever, Groq client) + baseline eval
- [ ] **Piece 4:** Retrieval & cross-reference experiments (hybrid search, R5 exception expansion)
- [ ] **Piece 5:** Grounding & refusal gate (`"not found"` for R4)
- [ ] **Piece 6:** FastAPI service, simple web UI (R6), full test suite, and Docker
