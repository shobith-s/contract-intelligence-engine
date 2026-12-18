"""Unit tests for chunking and BM25 retrieval."""

from contract_engine.retrieval import BM25Retriever, chunk_document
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
