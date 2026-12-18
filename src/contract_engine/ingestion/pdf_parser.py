"""Text-based PDF parser preserving page numbers and candidate section headings."""

from __future__ import annotations

import re
from pathlib import Path

from pypdf import PdfReader

from contract_engine.schemas import ParsedDocument, ParsedPage

# Matches common contract section headers:
# e.g. "ARTICLE IV - TERM", "Section 12.1 Termination", "1. DEFINITIONS", "14.2 Governing Law."
_HEADING_RE = re.compile(
    r"^(?:"
    r"(?:ARTICLE|SECTION|Article|Section)\s+[IVXLC0-9]+(?:\.[0-9]+)*[^\n]{0,90}"
    r"|"
    r"[0-9]{1,2}(?:\.[0-9]{1,2})*\.?\s+[A-Z][A-Za-z0-9 ,/&()'\"-]{2,90}"
    r")$"
)

_MIN_TEXT_CHARS_PER_PAGE = 20


def _clean_page_text(raw_text: str) -> str:
    """Normalize line endings and collapse runs of >2 blank lines."""
    lines = [line.rstrip() for line in raw_text.replace("\r\n", "\n").split("\n")]
    cleaned: list[str] = []
    blank_run = 0
    for line in lines:
        if not line.strip():
            blank_run += 1
            if blank_run <= 1:
                cleaned.append("")
        else:
            blank_run = 0
            cleaned.append(line)
    return "\n".join(cleaned).strip()


def _extract_headings(text: str) -> list[str]:
    """Return unique candidate section headings found in page text."""
    seen: set[str] = set()
    headings: list[str] = []
    for line in text.split("\n"):
        candidate = line.strip()
        if not candidate or len(candidate) > 120:
            continue
        if _HEADING_RE.match(candidate) and candidate not in seen:
            seen.add(candidate)
            headings.append(candidate)
    return headings


def parse_pdf(pdf_path: Path) -> ParsedDocument:
    """Parse a text-based PDF into pages with page numbers and section headings.

    Raises:
        FileNotFoundError: If ``pdf_path`` does not exist.
        ValueError: If the file cannot be opened as a PDF or has zero pages.
    """
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    try:
        reader = PdfReader(path)
    except Exception as exc:
        raise ValueError(f"Failed to open PDF '{path.name}': {exc}") from exc

    if len(reader.pages) == 0:
        raise ValueError(f"PDF '{path.name}' has 0 pages.")

    pages: list[ParsedPage] = []
    empty_pages: list[int] = []

    for idx, page in enumerate(reader.pages):
        page_num = idx + 1
        raw = page.extract_text() or ""
        text = _clean_page_text(raw)
        char_count = len(text.strip())
        if char_count < _MIN_TEXT_CHARS_PER_PAGE:
            empty_pages.append(page_num)
        pages.append(
            ParsedPage(
                page_number=page_num,
                text=text,
                char_count=char_count,
                section_headings=_extract_headings(text),
            )
        )

    return ParsedDocument(
        contract_id=path.stem,
        source_path=str(path),
        page_count=len(reader.pages),
        pages=pages,
        empty_pages=empty_pages,
    )
