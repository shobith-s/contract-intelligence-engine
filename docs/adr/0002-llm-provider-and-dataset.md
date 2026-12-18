# ADR 0002: Hosted LLM Provider and Evaluation Dataset

- **Date:** 2026-12-18
- **Status:** Accepted

## Context
The local machine has 8 GB RAM, ruling out local 7B+ LLM inference alongside PDF parsing and retrieval indices. We also need a public, permissively licensed dataset of English commercial contracts.

## Decision
1. Use the **Groq API** (free tier, no credit card required) with an OpenAI-compatible client interface as the initial hosted LLM provider (`llama-3.3-70b-versatile`), paired with retry/backoff logic for rate limits.
2. Use a curated subset of **CUAD v1** (Contract Understanding Atticus Dataset) for contracts and expert-annotated clause ground truth.

## Why
- Groq's LPU inference keeps latency low (supporting our `< 10s` P95 target) at zero cost during prototyping. Keeping the client interface provider-agnostic allows swapping models or providers later without touching retrieval logic.
- **License check:** CUAD v1 annotations are licensed under **CC BY 4.0** (free for academic and commercial use with attribution), and the underlying contracts are public SEC EDGAR filings.
