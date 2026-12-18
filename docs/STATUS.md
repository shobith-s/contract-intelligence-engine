# Project Status

Living summary of what the **Contract Intelligence Engine** can do today, what has been verified, and what comes next.

---

## Current Stage: Piece 2 Complete (PDF Parsing & Inspection)

### What the System Can Do Right Now
- **Configuration & Contracts:** Loads typed settings from `.env` (`config.py`) and enforces strict Pydantic data models (`ParsedPage`, `ParsedDocument`, `Citation`, `QueryResponse`, `EvalQuestion`).
- **Evaluation Dataset:** Includes 8 public CUAD v1 commercial contract PDFs and a 56-question benchmark (`eval/datasets/cuad_eval.json`) split into contract-disjoint `dev` (28) and `test` (28) sets, including 16 unanswerable questions.
- **PDF Ingestion (R1 foundation):** Parses text-based PDFs using `pypdf`, preserving 1-indexed page numbers, normalized text, empty-page flags (to catch scanned pages), and candidate section headings.

### Verified Checks
- `ruff check .` — passing
- `pytest` — 7 tests passing (`tests/test_schemas.py`, `tests/test_pdf_parser.py`)
- `scripts/inspect_pdfs.py` — verified clean text extraction across all 8 CUAD PDFs

---

## Next Stage: Piece 3 — Baseline RAG with Citations

### Goal
Make the system able to answer plain-English questions about a single contract (`R2`) with exact clause text and page number citations (`R3`), and record our first baseline scores (Recall@5, citation support, latency, and cost) on the `dev` set.

---

## Milestone Roadmap
- [x] **Piece 1:** Repo setup, ADRs, CUAD sample contracts, 56-question dev/test eval set
- [x] **Piece 2:** Pure-Python PDF parser (`pypdf`) + parsed output inspection
- [ ] **Piece 3:** Baseline RAG pipeline (chunking, BM25 baseline retriever, Groq client) + baseline eval
- [ ] **Piece 4:** Retrieval & cross-reference experiments (hybrid search, R5 exception expansion)
- [ ] **Piece 5:** Grounding & refusal gate (`"not found"` for R4)
- [ ] **Piece 6:** FastAPI service, simple web UI (R6), full test suite, and Docker
