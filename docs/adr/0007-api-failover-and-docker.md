# ADR 0007: FastAPI Service, Multi-Provider Failover, and Docker Packaging

- **Date:** 2026-12-25
- **Status:** Accepted

## Context
Milestone 6 requires an API, simple web UI (R6), automated tests, and Docker deployment while respecting free-tier rate limits (Groq 100 RPD, Gemini 20 RPD) and 8 GB RAM.

## Decision
1. **LLMClient Protocol + FallbackLLMClient:** Route live requests to `GroqClient` first and fail over to `GeminiClient` (`gemini-3.5-flash-lite`) if Groq exhausts retries.
2. **FastAPI:** Serve `/health`, `/contracts/upload`, `/contracts/{contract_id}/ask`, and static UI at `/` using our existing Pydantic models.
3. **Docker:** Use `python:3.12-slim` + `uv sync --frozen --no-dev` with a non-root `appuser`.

## Why
- Keeps serving resilient under tight free-tier quotas while maintaining strict single-provider isolation for offline evals.
- Zero Node.js runtime in production keeps memory and image footprint small.
