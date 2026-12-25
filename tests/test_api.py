"""Integration tests for the FastAPI service using TestClient."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from contract_engine.api import create_app
from contract_engine.config import get_settings
from contract_engine.generation.base import LLMCompletionResult


class _StubLLM:
    def __init__(self, payload: dict) -> None:
        self._payload = payload

    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.0,
        json_mode: bool = True,
    ) -> LLMCompletionResult:
        return LLMCompletionResult(
            content=json.dumps(self._payload),
            prompt_tokens=100,
            completion_tokens=20,
            latency_ms=12.0,
            provider="stub",
        )


def _sample_pdf_bytes() -> bytes:
    pdfs = sorted((get_settings().data_dir / "contracts").glob("*.pdf"))
    assert pdfs, "Expected sample CUAD PDFs in data/contracts/"
    return Path(pdfs[0]).read_bytes()


def test_health_and_root() -> None:
    client = TestClient(create_app(llm_client=_StubLLM({"is_not_found": True})))
    assert client.get("/health").json() == {"status": "ok", "contracts_loaded": 0}
    assert client.get("/").status_code == 200


def test_upload_rejects_non_pdf() -> None:
    client = TestClient(create_app(llm_client=_StubLLM({"is_not_found": True})))
    resp = client.post(
        "/contracts/upload",
        files={"file": ("notes.txt", b"hello world", "text/plain")},
    )
    assert resp.status_code == 400


def test_ask_missing_contract_returns_404() -> None:
    client = TestClient(create_app(llm_client=_StubLLM({"is_not_found": True})))
    resp = client.post("/contracts/unknown123/ask", json={"question": "Who are the parties?"})
    assert resp.status_code == 404


def test_upload_and_ask_not_found_flow() -> None:
    client = TestClient(
        create_app(
            llm_client=_StubLLM(
                {
                    "answer": "Not found in the provided contract.",
                    "is_not_found": True,
                    "citations": [],
                }
            )
        )
    )
    up = client.post(
        "/contracts/upload",
        files={"file": ("contract.pdf", _sample_pdf_bytes(), "application/pdf")},
    )
    assert up.status_code == 200
    data = up.json()
    assert data["page_count"] >= 1
    assert data["chunk_count"] >= 1

    ask = client.post(
        f"/contracts/{data['contract_id']}/ask",
        json={"question": "What is the SLA uptime guarantee?"},
    )
    assert ask.status_code == 200
    ans = ask.json()
    assert ans["is_not_found"] is True
    assert ans["citations"] == []
