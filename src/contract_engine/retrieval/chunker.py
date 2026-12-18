"""Page-aware overlapping text chunker."""

from __future__ import annotations

from contract_engine.schemas import ParsedDocument, TextChunk


def _split_page_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split text into overlapping windows, snapping to whitespace where possible."""
    if len(text) <= chunk_size:
        return [text]

    slices: list[str] = []
    start = 0
    step_back = min(overlap, chunk_size // 2)

    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            # Prefer breaking on a newline or space near the end of the window
            break_at = max(text.rfind("\n", start, end), text.rfind(" ", start, end))
            if break_at > start + chunk_size // 2:
                end = break_at

        piece = text[start:end].strip()
        if piece:
            slices.append(piece)

        if end >= len(text):
            break
        start = max(start + 1, end - step_back)

    return slices


def chunk_document(
    doc: ParsedDocument,
    chunk_size: int = 1200,
    overlap: int = 200,
) -> list[TextChunk]:
    """Convert a ParsedDocument into overlapping TextChunks with page and section metadata."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0:
        raise ValueError("overlap must be non-negative")

    chunks: list[TextChunk] = []
    current_section: str | None = None

    for page in doc.pages:
        if page.section_headings:
            current_section = page.section_headings[0]
        if not page.text.strip():
            continue

        pieces = _split_page_text(page.text, chunk_size=chunk_size, overlap=overlap)
        for idx, piece in enumerate(pieces):
            # Update section if a later heading on this page appears inside this chunk
            for heading in page.section_headings:
                if heading in piece:
                    current_section = heading
            chunks.append(
                TextChunk(
                    chunk_id=f"p{page.page_number}_c{idx}",
                    contract_id=doc.contract_id,
                    page_number=page.page_number,
                    section_title=current_section,
                    text=piece,
                )
            )

    return chunks
