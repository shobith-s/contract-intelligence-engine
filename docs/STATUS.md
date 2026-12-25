# Project Status

Living summary of what the **Contract Intelligence Engine** can do today, what has been verified, and what comes next.

---

## Current Stage: Piece 6 Complete (v1 Feature-Complete)

### What the System Can Do Right Now
- **PDF Ingestion (R1):** Parses text-based English PDFs using pure-Python `pypdf`, preserving 1-indexed page numbers, normalized text, empty-page flags, and candidate section headings.
- **Hybrid Retrieval & Cross-Reference Expansion (R5):** Expands plain-English queries with legal terminology, fuses BM25 + char n-gram TF-IDF cosine similarity via RRF with a Page-1 preamble boost, and expands explicit section/article cross-references.
- **Grounded Q&A & Refusal Gate (R2, R3, R4):** Verifies every cited `clause_text` against its retrieved chunk and enforces `"Not found in the provided contract."` when evidence is missing, unverified, or phrased as absence.
- **Multi-Provider Failover:** Routes live requests to `GroqClient` (`openai/gpt-oss-20b`) first and fails over to `GeminiClient` (`gemini-3.5-flash-lite`) if Groq exhausts retries.
- **Web Application & API (R6):**
  - FastAPI service (`/health`, `/contracts/upload`, `/contracts/{contract_id}/ask`, `/`)
  - Decoupled React + TypeScript + Vite + Tailwind CSS frontend (`frontend/src/components/...`) designed in Google Stitch (`Option 1: Split Workspace` + `Engine & Session Telemetry` card)
  - Multi-stage `Dockerfile` building the frontend bundle and serving it via `uvicorn`.

### Benchmark Results
| Split | Mode | Recall@5 | False Refusal | Unanswerable Refusal | Citation Presence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `dev` (28 Qs) | End-to-end (`hybrid-crossref` + grounding gate) | **95.0%** | **5.0%** | **100.0%** | **100.0%** |
| `test` (28 Qs, unseen) | Retrieval-only (`hybrid-crossref`) | **85.0%** | — | — | — |
| **PRD Target** | | **≥ 85%** | **≤ 10%** | **≥ 80%** | **≥ 90% (hand-checked)** |

### Verified Checks
- `npm run build` (`tsc -b && vite build`) — passing (`frontend/` → `src/contract_engine/api/static/`)
- `ruff check .` — passing
- `pytest` — 25 tests passing (`tests/test_api.py`, `tests/test_failover.py`, `tests/test_grounding.py`, `tests/test_pdf_parser.py`, `tests/test_qa_pipeline.py`, `tests/test_retrieval.py`, `tests/test_schemas.py`)

---

## Milestone Roadmap
- [x] **Piece 1:** Repo setup, ADRs, CUAD sample contracts, 56-question dev/test eval set
- [x] **Piece 2:** Pure-Python PDF parser (`pypdf`) + parsed output inspection
- [x] **Piece 3:** Baseline RAG pipeline (chunking, BM25 baseline retriever, Groq client) + baseline eval
- [x] **Piece 4:** Retrieval & cross-reference experiments (hybrid RRF + R5 cross-ref expansion)
- [x] **Piece 5:** Grounding & refusal gate (`"not found"` for R4)
- [x] **Piece 6:** FastAPI service, Stitch-designed React UI (R6), provider failover, tests, and Docker
