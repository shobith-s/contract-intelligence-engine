# ADR 0004: Baseline RAG Architecture (BM25 + Page-Aware Chunks + Groq REST)

- **Date:** 2026-12-18
- **Status:** Accepted

## Context
We need a measurable, end-to-end baseline for single-contract Q&A with clause citations (R2, R3) before tuning retrieval (Piece 4) or refusal gates (Piece 5).

## Decision
1. **Chunking:** Page-aware overlapping character windows (~1,200 chars, 200-char overlap) carrying `page_number` and nearest `section_heading`.
2. **Retriever:** Pure-Python **BM25** (`rank-bm25`) as our baseline.
3. **Generator:** Direct `httpx` client against Groq's OpenAI-compatible Chat Completions API with exponential backoff for `429` rate limits and strict JSON output mapping `chunk_id` → `page_number`.

## Why
- Establishes an interpretable, low-RAM baseline to benchmark Recall@5, latency, and token cost on the `dev` split before introducing dense embeddings or cross-reference expansion.
- Mapping `chunk_id` → `page_number` in Python guarantees the LLM cannot fabricate page numbers.
