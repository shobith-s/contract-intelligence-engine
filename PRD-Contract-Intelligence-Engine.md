# PRD: Contract Intelligence Engine

Shobith · Draft v0.1 · 17 December 2026

Lines marked **Your call** are proposed defaults. Confirm or change each one and note why.

## Problem

Finding a specific term in a long contract is slow, and a missed exception can change the answer. A reader needs a direct answer with the exact clauses behind it, or a clear statement that none was found.

## User

**Your call:** a founder or operations lead at a small company who reviews commercial agreements without an in-house lawyer. This is an assumption until you have spoken to someone like this.

## Goals

- Answer questions about one contract at a time, citing the supporting clauses.
- Say “not found” when the contract does not support an answer.
- Show, with measurements, what each retrieval change improved.

## Out of scope for v1

- Legal advice or risk ratings
- Comparing several contracts
- Scanned documents and OCR
- Contract drafting or editing
- Languages other than English

## Scope

**Your call:** English commercial agreements with selectable text, starting from the CUAD dataset (check its license first).

## Core questions

**Your call:** keep, replace or add to these.

1. Who are the parties?
2. When does the agreement take effect?
3. When does it expire?
4. Does it renew automatically?
5. How can either party terminate it?
6. What is the limit on liability?
7. What are the exceptions to that limit?
8. Which law governs it?
9. Can it be assigned to another company?
10. Is there a non-compete or exclusivity obligation?

## Requirements

| ID | Requirement | Priority |
| --- | --- | --- |
| R1 | Upload a text-based PDF and parse it with section and page references | Must |
| R2 | Ask a question about that contract in plain English | Must |
| R3 | Return an answer with the cited clause text and page number | Must |
| R4 | Return “not found” when evidence is missing | Must |
| R5 | Include exceptions and cross-referenced clauses that change the answer | Should |
| R6 | Provide a simple web interface | Should |

## Success criteria

These targets are starting guesses, not industry benchmarks. Revisit them after the baseline.

| Measure | Target |
| --- | --- |
| Recall@5 on labelled clauses | At least 85% |
| Answers fully supported by their citations (hand-checked) | At least 90% |
| Unanswerable questions correctly refused | At least 80% |
| Answerable questions wrongly refused | At most 10% |
| 95th percentile response time | Under 10 seconds |

**Your call:** a wrong answer is worse than “not found”, so the system should refuse when evidence is weak.

## Evaluation plan

- Build 50 to 100 labelled questions, including unanswerable ones.
- Split them into a development set for tuning and a held-out test set, with no contract in both.
- Record every experiment: configuration, scores, latency and cost.

## Constraints and risks

- The laptop has 8 GB RAM, so generation uses a hosted model. Use only public contracts.
- PDF parsing may lose structure. Inspect parsed output before tuning retrieval.
- An LLM judge can score wrongly. Hand-check a sample.

## Milestones

1. PRD agreed
2. Labelled question set
3. Baseline with citations
4. Retrieval experiments
5. Grounding and refusal checks
6. API, tests, Docker and deployed demo

## Open questions

- Who can try this and give feedback?
- What monthly budget is there for model calls?
- How many hours a week can you give it?
