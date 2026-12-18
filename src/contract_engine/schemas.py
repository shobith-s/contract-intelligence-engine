"""Core data contracts shared across ingestion, retrieval, generation, and evaluation."""

from typing import Literal

from pydantic import BaseModel, Field


class Citation(BaseModel):
    """A supporting clause excerpt and its location in the source contract."""

    clause_text: str = Field(..., min_length=1)
    page_number: int = Field(..., ge=1)
    section_title: str | None = None


class QueryResponse(BaseModel):
    """Structured answer returned for a single contract question."""

    question: str
    answer: str
    is_not_found: bool = False
    citations: list[Citation] = Field(default_factory=list)
    latency_ms: float | None = Field(default=None, ge=0.0)


class EvalQuestion(BaseModel):
    """A single labelled evaluation question for offline benchmarking."""

    id: str
    contract_id: str
    split: Literal["dev", "test"]
    question: str
    is_answerable: bool
    expected_answer: str | None = None
    gold_clauses: list[str] = Field(default_factory=list)
    category: str | None = None
