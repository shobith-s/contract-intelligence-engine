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


class ParsedPage(BaseModel):
    """Extracted text and structural metadata for a single PDF page."""

    page_number: int = Field(..., ge=1)
    text: str
    char_count: int = Field(..., ge=0)
    section_headings: list[str] = Field(default_factory=list)


class ParsedDocument(BaseModel):
    """Full parsed representation of a single contract PDF."""

    contract_id: str
    source_path: str
    page_count: int = Field(..., ge=1)
    pages: list[ParsedPage]
    empty_pages: list[int] = Field(default_factory=list)


class TextChunk(BaseModel):
    """A retrievable text segment linked to a specific page and section."""

    chunk_id: str
    contract_id: str
    page_number: int = Field(..., ge=1)
    section_title: str | None = None
    text: str = Field(..., min_length=1)


class RetrievedChunk(BaseModel):
    """A retrieved chunk with its similarity/relevance score."""

    chunk: TextChunk
    score: float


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
