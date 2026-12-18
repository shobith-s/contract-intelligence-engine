"""Unit tests for GroqClient and QA pipeline using httpx.MockTransport."""

import json

import httpx

from contract_engine.generation import GroqClient, answer_question
from contract_engine.retrieval import BM25Retriever
from contract_engine.schemas import TextChunk


def _mock_transport(payload: dict, status_code: int = 200) -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status_code=status_code, json=payload)

    return httpx.MockTransport(handler)


def _sample_retriever() -> BM25Retriever:
    chunks = [
        TextChunk(
            chunk_id="p4_c0",
            contract_id="demo",
            page_number=4,
            section_title="9. Governing Law",
            text="This Agreement shall be governed by the laws of New York.",
        )
    ]
    return BM25Retriever(chunks)


def test_answer_question_maps_chunk_id_to_page_number() -> None:
    llm_json = {
        "answer": "The agreement is governed by New York law.",
        "is_not_found": False,
        "citations": [
            {
                "chunk_id": "p4_c0",
                "clause_text": "This Agreement shall be governed by the laws of New York.",
            }
        ],
    }
    transport = _mock_transport(
        {
            "choices": [{"message": {"content": json.dumps(llm_json)}}],
            "usage": {"prompt_tokens": 120, "completion_tokens": 35},
        }
    )
    client = GroqClient(api_key="test-key", transport=transport)
    resp, usage = answer_question("Which law governs?", _sample_retriever(), client)

    assert not resp.is_not_found
    assert resp.citations[0].page_number == 4
    assert resp.citations[0].section_title == "9. Governing Law"
    assert usage["prompt_tokens"] == 120


def test_answer_question_handles_not_found() -> None:
    llm_json = {
        "answer": "Not found in the provided contract.",
        "is_not_found": True,
        "citations": [],
    }
    transport = _mock_transport(
        {
            "choices": [{"message": {"content": json.dumps(llm_json)}}],
            "usage": {"prompt_tokens": 90, "completion_tokens": 20},
        }
    )
    client = GroqClient(api_key="test-key", transport=transport)
    resp, _ = answer_question("What is the SLA uptime?", _sample_retriever(), client)

    assert resp.is_not_found
    assert resp.citations == []
