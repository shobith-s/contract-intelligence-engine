"""Unit tests for the PDF parser."""

from pathlib import Path

import pytest
from pypdf import PdfWriter

from contract_engine.config import get_settings
from contract_engine.ingestion import parse_pdf


def test_parse_real_cuad_contract() -> None:
    contracts_dir = get_settings().data_dir / "contracts"
    pdfs = sorted(contracts_dir.glob("*.pdf"))
    assert pdfs, "Expected sample CUAD PDFs in data/contracts/"

    parsed = parse_pdf(pdfs[0])
    assert parsed.page_count >= 1
    assert parsed.pages[0].page_number == 1
    assert parsed.pages[0].char_count > 0


def test_parse_pdf_detects_blank_page(tmp_path: Path) -> None:
    blank_pdf = tmp_path / "blank.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    with blank_pdf.open("wb") as f:
        writer.write(f)

    parsed = parse_pdf(blank_pdf)
    assert parsed.page_count == 1
    assert parsed.empty_pages == [1]


def test_parse_pdf_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        parse_pdf(tmp_path / "does_not_exist.pdf")


def test_parse_pdf_invalid_file(tmp_path: Path) -> None:
    bad_file = tmp_path / "not_a_pdf.pdf"
    bad_file.write_text("definitely not a pdf", encoding="utf-8")
    with pytest.raises(ValueError, match="Failed to open PDF"):
        parse_pdf(bad_file)
