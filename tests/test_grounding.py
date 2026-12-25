"""Unit tests for the deterministic grounding and refusal gate."""

from contract_engine.generation.grounding import apply_grounding_gate, verify_quote_in_chunk
from contract_engine.schemas import TextChunk


def _chunk() -> dict[str, TextChunk]:
    return {
        "p3_c0": TextChunk(
            chunk_id="p3_c0",
            contract_id="demo",
            page_number=3,
            section_title="5. Term",
            text="This Agreement shall remain in effect for two (2) years from the Effective Date.",
        )
    }


def test_verify_quote_in_chunk_accepts_verbatim_and_rejects_fabricated() -> None:
    chunk_text = _chunk()["p3_c0"].text
    assert verify_quote_in_chunk("remain in effect for two (2) years", chunk_text)
    assert not verify_quote_in_chunk("automatically renews for five years", chunk_text)


def test_grounding_gate_refuses_when_quote_is_fabricated() -> None:
    answer, is_not_found, citations = apply_grounding_gate(
        answer="It renews automatically for five years.",
        is_not_found=False,
        raw_citations=[
            {"chunk_id": "p3_c0", "clause_text": "automatically renews for five years"}
        ],
        chunk_map=_chunk(),
    )
    assert is_not_found is True
    assert citations == []
    assert answer == "Not found in the provided contract."


def test_grounding_gate_refuses_absence_phrasing() -> None:
    answer, is_not_found, citations = apply_grounding_gate(
        answer="The agreement does not contain a non-compete clause.",
        is_not_found=False,
        raw_citations=[
            {
                "chunk_id": "p3_c0",
                "clause_text": "This Agreement shall remain in effect for two (2) years",
            }
        ],
        chunk_map=_chunk(),
    )
    assert is_not_found is True
    assert citations == []


def test_grounding_gate_passes_valid_grounded_answer() -> None:
    answer, is_not_found, citations = apply_grounding_gate(
        answer="The agreement lasts for two years from the Effective Date.",
        is_not_found=False,
        raw_citations=[
            {
                "chunk_id": "p3_c0",
                "clause_text": "remain in effect for two (2) years from the Effective Date",
            }
        ],
        chunk_map=_chunk(),
    )
    assert is_not_found is False
    assert len(citations) == 1
    assert citations[0].page_number == 3
