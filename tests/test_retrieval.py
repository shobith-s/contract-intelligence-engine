"""Unit tests for chunking and BM25 retrieval."""

from contract_engine.retrieval import (
    BM25Retriever,
    CrossRefRetriever,
    HybridRetriever,
    chunk_document,
    expand_legal_query,
    extract_section_refs,
)
from contract_engine.schemas import ParsedDocument, ParsedPage


def _sample_doc() -> ParsedDocument:
    return ParsedDocument(
        contract_id="demo",
        source_path="demo.pdf",
        page_count=4,
        pages=[
            ParsedPage(
                page_number=1,
                text=(
                    "1. DEFINITIONS\n"
                    "This Agreement is between Alpha Corp and Beta LLC.\n"
                    "The Effective Date is January 1, 2026."
                ),
                char_count=100,
                section_headings=["1. DEFINITIONS"],
            ),
            ParsedPage(
                page_number=2,
                text="2. SERVICES\nVendor shall deliver cloud hosting and maintenance.",
                char_count=64,
                section_headings=["2. SERVICES"],
            ),
            ParsedPage(
                page_number=3,
                text="3. FEES\nCustomer shall pay monthly invoices within thirty days.",
                char_count=63,
                section_headings=["3. FEES"],
            ),
            ParsedPage(
                page_number=4,
                text=(
                    "12. GOVERNING LAW\n"
                    "This Agreement shall be governed by the laws of the State of Delaware."
                ),
                char_count=88,
                section_headings=["12. GOVERNING LAW"],
            ),
        ],
    )


def test_chunk_document_preserves_pages_and_sections() -> None:
    chunks = chunk_document(_sample_doc(), chunk_size=500, overlap=50)
    assert len(chunks) == 4
    assert chunks[0].page_number == 1
    assert chunks[0].section_title == "1. DEFINITIONS"
    assert chunks[3].page_number == 4
    assert chunks[3].section_title == "12. GOVERNING LAW"


def test_bm25_retriever_ranks_relevant_chunk_first() -> None:
    chunks = chunk_document(_sample_doc(), chunk_size=500, overlap=50)
    retriever = BM25Retriever(chunks)
    results = retriever.retrieve("Which law governs this agreement Delaware?", top_k=2)
    assert len(results) == 2
    assert results[0].chunk.page_number == 4
    assert "Delaware" in results[0].chunk.text


def test_legal_query_expansion() -> None:
    expanded = expand_legal_query("Who are the parties?")
    assert "entered into" in expanded


def test_hybrid_retriever_boosts_preamble_for_parties() -> None:
    chunks = chunk_document(_sample_doc(), chunk_size=500, overlap=50)
    retriever = HybridRetriever(chunks)
    results = retriever.retrieve("Who are the parties?", top_k=2)
    assert results[0].chunk.page_number == 1


def test_cross_ref_retriever_pulls_referenced_section() -> None:
    doc = ParsedDocument(
        contract_id="xref",
        source_path="xref.pdf",
        page_count=4,
        pages=[
            ParsedPage(
                page_number=1,
                text=(
                    "1. LIABILITY\n"
                    "Liability is capped at fees paid, except as set forth in Section 4.2."
                ),
                char_count=84,
                section_headings=["1. LIABILITY"],
            ),
            ParsedPage(page_number=2, text="2. FEES\nMonthly fees apply.", char_count=27),
            ParsedPage(page_number=3, text="3. TERM\nOne year term.", char_count=22),
            ParsedPage(
                page_number=4,
                text="Section 4.2 Exceptions\nIndemnification obligations are uncapped.",
                char_count=64,
                section_headings=["Section 4.2 Exceptions"],
            ),
        ],
    )
    chunks = chunk_document(doc, chunk_size=500, overlap=50)
    assert "Section 4.2" in extract_section_refs(chunks[0].text)
    retriever = CrossRefRetriever(BM25Retriever(chunks), chunks=chunks, max_extra=1)
    results = retriever.retrieve("What is the liability cap?", top_k=1)
    page_nums = {r.chunk.page_number for r in results}
    assert {1, 4}.issubset(page_nums)
