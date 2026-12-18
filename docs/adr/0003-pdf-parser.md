# ADR 0003: PDF Parsing Library (`pypdf`)

- **Date:** 2026-12-18
- **Status:** Accepted (supersedes initial `pymupdf` choice)

## Context
Requirement R1 requires uploading a text-based PDF and parsing it with section and page references. We initially tested `pymupdf`, but Windows Application Control on the local workstation blocked `pymupdf`'s unsigned native `_extra` DLL (`os error 4551` / `ImportError`).

## Decision
Use **`pypdf`** (pure Python) as the v1 PDF extraction backend.

## Why
- **Zero native DLLs:** Pure Python runs cleanly under strict Windows Application Control policies and keeps the Docker image minimal.
- **Sufficient for v1 scope:** V1 targets English text-based commercial PDFs (not scanned OCR or complex multi-column layouts). We will inspect the parsed output across all 8 CUAD PDFs to verify extraction quality before tuning retrieval.
