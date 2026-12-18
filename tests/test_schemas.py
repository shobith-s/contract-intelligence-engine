"""Smoke tests for configuration and core Pydantic schemas."""

from contract_engine.config import get_settings
from contract_engine.schemas import Citation, EvalQuestion, QueryResponse


def test_settings_defaults() -> None:
    settings = get_settings()
    assert settings.groq_model == "llama-3.3-70b-versatile"
    assert settings.llm_max_retries == 3


def test_query_response_with_citation() -> None:
    resp = QueryResponse(
        question="Which law governs it?",
        answer="This agreement is governed by the laws of Delaware.",
        is_not_found=False,
        citations=[
            Citation(
                clause_text=(
                    "This Agreement shall be governed by the laws of the State of Delaware."
                ),
                page_number=12,
                section_title="14. Governing Law",
            )
        ],
    )
    assert not resp.is_not_found
    assert len(resp.citations) == 1
    assert resp.citations[0].page_number == 12


def test_eval_question_unanswerable() -> None:
    q = EvalQuestion(
        id="q-001",
        contract_id="sample_contract",
        split="dev",
        question="What is the SLA uptime guarantee?",
        is_answerable=False,
    )
    assert q.split == "dev"
    assert q.gold_clauses == []
