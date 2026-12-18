"""Inspect parsed PDF output across all contracts in data/contracts/."""

from __future__ import annotations

from contract_engine.config import get_settings
from contract_engine.ingestion import parse_pdf


def main() -> None:
    settings = get_settings()
    contracts_dir = settings.data_dir / "contracts"
    pdfs = sorted(contracts_dir.glob("*.pdf"))
    if not pdfs:
        print(f"No PDFs found in {contracts_dir}")
        return

    print(f"Inspecting {len(pdfs)} PDFs in {contracts_dir}\n")
    for pdf_path in pdfs:
        parsed = parse_pdf(pdf_path)
        total_chars = sum(p.char_count for p in parsed.pages)
        avg_chars = total_chars // parsed.page_count
        all_headings = [h for p in parsed.pages for h in p.section_headings]
        print(f"=== {parsed.contract_id} ===")
        print(
            f"  Pages: {parsed.page_count} | Avg chars/page: {avg_chars} | "
            f"Empty pages: {parsed.empty_pages or 'None'}"
        )
        print(f"  Candidate headings ({len(all_headings)}): {all_headings[:6]}")
        sample = parsed.pages[0].text[:300].replace("\n", " ")
        print(f"  Page 1 preview: {sample!r}\n")


if __name__ == "__main__":
    main()
