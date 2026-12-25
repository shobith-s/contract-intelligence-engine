# Project Status

Living summary of what the **Contract Intelligence Engine** can do today, what has been verified, and what comes next.

---

## Current Stage: Piece 5 Complete (Grounding & Refusal Gate)

### What the System Can Do Right Now
- **Configuration & Contracts:** Loads typed settings from `.env` (`config.py`) and enforces strict Pydantic data models (`ParsedPage`, `ParsedDocument`, `TextChunk`, `RetrievedChunk`, `Citation`, `QueryResponse`, `EvalQuestion`).
- **Evaluation Dataset:** Includes 8 public CUAD v1 commercial contract PDFs and a 56-question benchmark (`eval/datasets/cuad_eval.json`) split into contract-disjoint `dev` (28) and `test` (28) sets, including 16 unanswerable questions.
- **PDF Ingestion (R1):** Parses text-based PDFs using `pypdf`, preserving 1-indexed page numbers, normalized text, empty-page flags, and candidate section headings.
- **Hybrid Retrieval & Cross-Reference Expansion (R5):**
  - Expands plain-English queries with commercial contract terminology (`query_expander.py`).
  - Fuses BM25 + pure-Python char n-gram TF-IDF cosine similarity via Reciprocal Rank Fusion (RRF) with a Page-1 preamble boost (`hybrid_retriever.py`).
  - Scans top-k chunks for explicit section/article references and pulls referenced sections into context (`cross_ref.py`).
- **Grounded Q&A & Refusal Gate (R2, R3, R4):**
  - Verifies every cited `clause_text` against its retrieved chunk (`grounding.py`).
  - Enforces `"Not found in the provided contract."` when evidence is missing, unverified, or phrased as absence.
  - Includes transient transport-error + `429`/`5xx` exponential backoff in `GroqClient`.

### Benchmark Results
| Split | Mode | Recall@5 | False Refusal | Unanswerable Refusal | Citation Presence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `dev` (28 Qs) | End-to-end (`hybrid-crossref` + grounding gate) | **95.0%** | **5.0%** | **100.0%** | **100.0%** |
| `test` (28 Qs, unseen) | Retrieval-only (`hybrid-crossref`) | **85.0%** | — | — | — |
| **PRD Target** | | **≥ 85%** | **≤ 10%** | **≥ 80%** | **≥ 90% (hand-checked)** |

### Verified Checks
- `ruff check .` — passing
- `pytest` — 18 tests passing (`tests/test_schemas.py`, `tests/test_pdf_parser.py`, `tests/test_retrieval.py`, `tests/test_qa_pipeline.py`, `tests/test_grounding.py`)
- `eval/experiments.jsonl` — all runs logged with git SHA, config, and metrics

---

## Next Stage: Piece 6 — API, Simple Web UI, Provider Failover, Tests & Docker

### Goal
Wrap the engine in a FastAPI service + simple web UI (`R6`), add an `LLMClient` protocol with Groq → Gemini (`gemini-3.5-flash-lite`) failover for rate-limit resilience, expand automated tests, and package everything in a `Dockerfile`.

---

## Milestone Roadmap
- [x] **Piece 1:** Repo setup, ADRs, CUAD sample contracts, 56-question dev/test eval set
- [x] **Piece 2:** Pure-Python PDF parser (`pypdf`) + parsed output inspection
- [x] **Piece 3:** Baseline RAG pipeline (chunking, BM25 baseline retriever, Groq client) + baseline eval
- [x] **Piece 4:** Retrieval & cross-reference experiments (hybrid RRF + R5 cross-ref expansion)
- [x] **Piece 5:** Grounding & refusal gate (`"not found"` for R4)
- [ ] **Piece 6:** FastAPI service, simple web UI (R6), provider failover, tests, and Docker
