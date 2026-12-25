# ADR 0006: Deterministic Grounding & Refusal Gate

- **Date:** 2026-12-25
- **Status:** Accepted

## Context
In Piece 4, `hybrid-crossref` achieved 100% Recall@5 and 0% false refusals, but `unanswerable_refusal_rate` dropped from 75.0% to 37.5% because the LLM answered *"does not contain..."* with `is_not_found: false` or cited tangential/paraphrased text.

## Decision
Add a 3-layer deterministic grounding gate (`src/contract_engine/generation/grounding.py`):
1. Explicit prompt instruction to set `is_not_found: true` whenever the requested clause/obligation is absent.
2. Deterministic quote verification checking each cited `clause_text` against its retrieved `chunk.text` (normalized substring or `>= 85%` word overlap).
3. Post-generation refusal override when zero verified citations remain or the answer expresses absence.

## Why
- Enforces the PRD principle *"a wrong answer is worse than 'not found'"* without extra LLM calls or latency.
