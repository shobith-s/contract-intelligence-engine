"""Deterministic citation verification and refusal gate (Requirement R4)."""

from __future__ import annotations

import re

from contract_engine.schemas import Citation, TextChunk

_WS_RE = re.compile(r"\s+")
_WORD_RE = re.compile(r"[a-z0-9]+")

_ABSENCE_PHRASES: tuple[str, ...] = (
    "not found in the provided",
    "not mentioned in the provided",
    "does not mention",
    "does not contain",
    "does not specify",
    "does not state",
    "does not include",
    "no mention of",
    "not specified in",
    "not stated in",
    "cannot be determined",
    "no information provided",
    "there is no provision",
    "no auto-renewal",
    "no automatic renewal",
    "no non-compete",
    "no exclusivity",
)


def _norm(text: str) -> str:
    return _WS_RE.sub(" ", text).strip().lower()


def verify_quote_in_chunk(quote: str, chunk_text: str) -> bool:
    """Return True if ``quote`` is verbatim or >=85% token-matched in ``chunk_text``."""
    q_norm = _norm(quote)
    c_norm = _norm(chunk_text)
    if not q_norm or not c_norm:
        return False
    if q_norm in c_norm:
        return True

    q_words = _WORD_RE.findall(q_norm)
    if len(q_words) < 4:
        return False
    c_words = set(_WORD_RE.findall(c_norm))
    overlap = sum(1 for w in q_words if w in c_words) / len(q_words)
    return overlap >= 0.85


def is_absence_answer(answer: str) -> bool:
    """Return True if the generated answer itself states that the clause is absent."""
    lowered = _norm(answer)
    return any(phrase in lowered for phrase in _ABSENCE_PHRASES)


def apply_grounding_gate(
    answer: str,
    is_not_found: bool,
    raw_citations: list[object],
    chunk_map: dict[str, TextChunk],
) -> tuple[str, bool, list[Citation]]:
    """Verify citations against retrieved chunks and enforce refusal when ungrounded."""
    if is_not_found:
        return "Not found in the provided contract.", True, []

    verified: list[Citation] = []
    for item in raw_citations:
        if not isinstance(item, dict):
            continue
        cid = str(item.get("chunk_id", ""))
        quote = str(item.get("clause_text", "")).strip()
        chunk = chunk_map.get(cid)
        if chunk is not None and quote and verify_quote_in_chunk(quote, chunk.text):
            verified.append(
                Citation(
                    clause_text=quote,
                    page_number=chunk.page_number,
                    section_title=chunk.section_title,
                )
            )

    clean_answer = answer.strip()
    if not clean_answer or not verified or is_absence_answer(clean_answer):
        return "Not found in the provided contract.", True, []

    return clean_answer, False, verified
