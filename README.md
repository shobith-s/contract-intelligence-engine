# Contract Intelligence Engine

A single-contract Q&A engine that answers plain-English questions about commercial agreements with **verbatim clause citations and page numbers**—or explicitly returns **`"Not found in the provided contract."`** when evidence is missing.

Designed for founders and operations leads reviewing commercial agreements without an in-house lawyer, and built with measurable evaluation gates at every stage.

---

## Key Capabilities

- **Text-Based PDF Ingestion (`pypdf`):** Extracts 1-indexed pages, normalized text, candidate section headings, and flags empty/scanned pages.
- **Hybrid Retrieval + Cross-Reference Expansion:**
  - Expands plain-English queries with commercial contract terminology.
  - Fuses **BM25** lexical search and **character n-gram TF-IDF cosine similarity** via **Reciprocal Rank Fusion (RRF)** with a Page-1 preamble boost.
  - Detects explicit section/article cross-references (e.g., `"Section 8.2"`, `"Article IV"`) and pulls referenced clauses into context.
- **Deterministic Grounding & Refusal Gate:**
  - Verifies every cited `clause_text` against its retrieved chunk before returning an answer.
  - Forces `"Not found in the provided contract."` whenever citations fail verification or the model expresses absence.
- **Multi-Provider LLM Failover:** Routes requests to **Groq** (`openai/gpt-oss-20b`) with exponential backoff on `429`/network errors and automatically fails over to **Google Gemini** (`gemini-3.5-flash-lite`) if needed.
- **Decoupled Web UI + FastAPI Service:** React + TypeScript + Vite + Tailwind CSS workspace (designed in Google Stitch) served by FastAPI.

---

## Benchmark Results (CUAD v1 Subset, CC BY 4.0)

Evaluated on a 56-question benchmark (`eval/datasets/cuad_eval.json`) with a strict **contract-disjoint** split (`28 dev` / `28 test`, including `16` unanswerable questions):

| Split | Mode | Recall@5 | False Refusal | Unanswerable Refusal | Citation Presence |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `dev` (28 Qs) | Baseline BM25 | 55.0% | 50.0% | 75.0% | 100.0% |
| `dev` (28 Qs) | **Hybrid + Cross-Ref + Grounding Gate** | **95.0%** | **5.0%** | **100.0%** | **100.0%** |
| `test` (28 Qs, unseen) | Hybrid + Cross-Ref (retrieval-only) | **85.0%** | — | — | — |
| **PRD Target** | | **≥ 85%** | **≤ 10%** | **≥ 80%** | **≥ 90%** |

---

## Project Structure

```text
├── src/contract_engine/
│   ├── ingestion/         # Text-based PDF parser (pypdf)
│   ├── retrieval/         # Chunker, query expander, hybrid RRF, cross-ref expander
│   ├── generation/        # Groq & Gemini clients, failover, grounding & refusal gate
│   └── api/               # FastAPI service (/health, /contracts/upload, /ask) + static UI
├── frontend/              # Decoupled React + TypeScript + Vite + Tailwind UI
├── eval/                  # CUAD dev/test datasets, evaluation runner, experiment logs
├── tests/                 # Unit & API integration tests (pytest)
├── docs/
│   ├── adr/               # Architecture Decision Records (ADR 0001–0007)
│   └── STATUS.md          # Living milestone & benchmark tracker
├── Dockerfile             # Multi-stage Node + Python/uv production container
└── pyproject.toml         # Python dependencies, ruff, and pytest config
```

---

## Quickstart (Local)

### Prerequisites
- Python 3.12+ and [`uv`](https://docs.astral.sh/uv/)
- Node.js 22+ (for building the frontend)
- A free [Groq API key](https://console.groq.com/keys) (and optional [Gemini API key](https://aistudio.google.com/) for failover)

### 1. Install Backend Dependencies
```powershell
uv sync
```

### 2. Build Frontend UI
```powershell
Push-Location frontend
npm install
npm run build
Pop-Location
```

### 3. Configure Environment & Run
Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
GEMINI_API_KEY=your_optional_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Start the server:
```powershell
uv run uvicorn contract_engine.api.app:app --reload --port 8000
```
Open `http://127.0.0.1:8000` in your browser (or `http://127.0.0.1:8000/docs` for Swagger API docs).

### 4. Run Tests & Linter
```powershell
uv run pytest
uv run ruff check .
```

---

## Docker

```bash
docker build -t contract-intelligence-engine .
docker run --env-file .env -p 8000:8000 contract-intelligence-engine
```

---

## Documentation
- [Project Status & Milestones](docs/STATUS.md)
- [Architecture Decision Records](docs/adr/)
- [Product Requirements Document](PRD-Contract-Intelligence-Engine.md)
