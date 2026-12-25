# ADR 0005: Hybrid Retrieval, Legal Query Expansion, and Cross-Reference Expansion

- **Date:** 2026-12-18
- **Status:** Accepted

## Context
Our Piece 3 baseline (`BM25Retriever`) achieved **55.0% Recall@5** on the `dev` split (target: `>= 85%`). Most misses came from vocabulary mismatch (e.g., *"parties"* vs *"by and between"*, *"expire"* vs *"term of X years"*) and missing exceptions/cross-referenced clauses (R5). Meanwhile, local 8 GB RAM and Windows Application Control preclude heavy PyTorch/Cython embedding stacks.

## Decision
1. **Retriever Protocol:** Introduce a `Retriever` protocol (`retrieve(query, top_k) -> list[RetrievedChunk]`) so retrievers can be swapped and benchmarked cleanly.
2. **Legal Query Expansion:** Expand plain-English queries with deterministic commercial-contract synonyms.
3. **Pure-Python Hybrid RRF + Preamble Boost:** Combine BM25 with character n-gram TF-IDF cosine similarity via Reciprocal Rank Fusion (RRF), plus a mild Page-1 boost for party/effective-date queries.
4. **Cross-Reference Expander (R5):** Parse retrieved chunks for references (`Section X.Y`, `Article IV`, `except as provided in...`) and pull matching section chunks into the returned context.

## Why
- Zero native DLLs, minimal RAM, deterministic, and every stage is independently measurable in `eval/experiments.jsonl`.
