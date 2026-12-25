"""FastAPI application factory and endpoints for single-contract Q&A."""

from __future__ import annotations

import tempfile
import uuid
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from contract_engine.config import get_settings
from contract_engine.generation import (
    FallbackLLMClient,
    GeminiClient,
    GroqClient,
    LLMClient,
    answer_question,
)
from contract_engine.ingestion import parse_pdf
from contract_engine.retrieval import CrossRefRetriever, HybridRetriever, Retriever, chunk_document
from contract_engine.schemas import QueryResponse

_STATIC_DIR = Path(__file__).resolve().parent / "static"
_STATIC_INDEX = _STATIC_DIR / "index.html"


class UploadResponse(BaseModel):
    """Metadata returned after uploading and indexing a contract PDF."""

    contract_id: str
    filename: str
    page_count: int
    chunk_count: int
    empty_pages: list[int] = Field(default_factory=list)


class AskRequest(BaseModel):
    """Plain-English question payload."""

    question: str = Field(..., min_length=1, max_length=1000)


def _build_default_llm() -> LLMClient:
    settings = get_settings()
    clients: list[LLMClient] = []
    if settings.groq_api_key:
        clients.append(
            GroqClient(
                api_key=settings.groq_api_key,
                model=settings.groq_model,
                timeout_seconds=settings.llm_timeout_seconds,
                max_retries=settings.llm_max_retries,
            )
        )
    if settings.gemini_api_key:
        clients.append(
            GeminiClient(
                api_key=settings.gemini_api_key,
                model=settings.gemini_model,
                timeout_seconds=settings.llm_timeout_seconds,
            )
        )
    if not clients:
        raise RuntimeError("No LLM API key configured (set GROQ_API_KEY or GEMINI_API_KEY).")
    return FallbackLLMClient(clients)


def create_app(llm_client: LLMClient | None = None) -> FastAPI:
    """Create a configured FastAPI application instance."""
    application = FastAPI(
        title="Contract Intelligence Engine",
        version="0.1.0",
        description="Single-contract Q&A with clause citations and strict refusal grounding.",
    )
    assets_dir = _STATIC_DIR / "assets"
    if assets_dir.exists():
        application.mount("/assets", StaticFiles(directory=assets_dir), name="assets")
    store: dict[str, Retriever] = {}

    def _get_llm() -> LLMClient:
        nonlocal llm_client
        if llm_client is None:
            llm_client = _build_default_llm()
        return llm_client

    @application.get("/", response_class=HTMLResponse)
    def serve_ui() -> HTMLResponse:
        if _STATIC_INDEX.exists():
            return HTMLResponse(_STATIC_INDEX.read_text(encoding="utf-8"))
        return HTMLResponse(
            "<html><body><h1>Contract Intelligence Engine</h1>"
            "<p>API is running. Visit <a href='/docs'>/docs</a>.</p></body></html>"
        )

    @application.get("/health")
    def health() -> dict[str, object]:
        return {"status": "ok", "contracts_loaded": len(store)}

    @application.post("/contracts/upload", response_model=UploadResponse)
    async def upload_contract(file: UploadFile = File(...)) -> UploadResponse:  # noqa: B008
        filename = file.filename or "contract.pdf"
        if not filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only text-based .pdf files are supported.")

        raw_bytes = await file.read()
        if not raw_bytes:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir) / Path(filename).name
            tmp_path.write_bytes(raw_bytes)
            try:
                doc = parse_pdf(tmp_path)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc

        chunks = chunk_document(doc, chunk_size=1200, overlap=200)
        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No selectable text found in PDF (scanned PDFs are not supported in v1).",
            )

        retriever = CrossRefRetriever(HybridRetriever(chunks), chunks=chunks, max_extra=2)
        contract_id = uuid.uuid4().hex[:12]
        store[contract_id] = retriever

        return UploadResponse(
            contract_id=contract_id,
            filename=filename,
            page_count=doc.page_count,
            chunk_count=len(chunks),
            empty_pages=doc.empty_pages,
        )

    @application.post("/contracts/{contract_id}/ask", response_model=QueryResponse)
    def ask_contract(contract_id: str, payload: AskRequest) -> QueryResponse:
        retriever = store.get(contract_id)
        if retriever is None:
            raise HTTPException(status_code=404, detail=f"Contract '{contract_id}' not found.")

        question = payload.question.strip()
        if not question:
            raise HTTPException(status_code=400, detail="Question must not be empty.")

        try:
            response, _ = answer_question(
                question=question,
                retriever=retriever,
                llm=_get_llm(),
                top_k=5,
            )
        except RuntimeError as exc:
            raise HTTPException(status_code=502, detail=f"LLM provider error: {exc}") from exc
        return response

    return application


app = create_app()
