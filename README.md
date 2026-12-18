# Contract Intelligence Engine

Single-contract Q&A engine that answers plain-English questions about commercial agreements with exact clause-level citations—or returns `"not found"` when evidence is missing.

## Project Structure

```text
├── src/contract_engine/   # Core application modules
├── tests/                 # Unit and integration tests (pytest)
├── eval/                  # Labelled dev/test datasets and experiment logs
├── data/                  # Sample contracts (CUAD subset, CC BY 4.0)
├── docs/adr/              # Architecture Decision Records
├── pyproject.toml         # Dependencies, ruff, and pytest config
└── .env.example           # Environment variable template
```

## Quickstart

```powershell
# 1. Install dependencies
uv sync

# 2. Configure environment
Copy-Item .env.example .env
# Add your GROQ_API_KEY to .env

# 3. Run tests & linter
uv run pytest
uv run ruff check .
```
