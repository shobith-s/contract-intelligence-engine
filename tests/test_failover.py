"""Unit tests for GeminiClient and FallbackLLMClient."""

import json

import httpx
import pytest

from contract_engine.generation import (
    FallbackLLMClient,
    GeminiClient,
    GroqClient,
)


def test_gemini_client_parses_response() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {"text": json.dumps({"answer": "OK", "is_not_found": False})}
                            ]
                        }
                    }
                ],
                "usageMetadata": {"promptTokenCount": 50, "candidatesTokenCount": 10},
            },
        )

    client = GeminiClient(api_key="test-key", transport=httpx.MockTransport(handler))
    res = client.complete("sys", "usr")
    assert '"answer": "OK"' in res.content
    assert res.prompt_tokens == 50
    assert res.completion_tokens == 10
    assert res.provider.startswith("gemini:")


def test_fallback_client_switches_when_primary_fails() -> None:
    groq_429 = GroqClient(
        api_key="k1",
        max_retries=0,
        transport=httpx.MockTransport(lambda req: httpx.Response(429, text="rate limit")),
    )
    gemini_ok = GeminiClient(
        api_key="k2",
        max_retries=0,
        transport=httpx.MockTransport(
            lambda req: httpx.Response(
                200,
                json={"candidates": [{"content": {"parts": [{"text": "fallback ok"}]}}]},
            )
        ),
    )

    client = FallbackLLMClient([groq_429, gemini_ok])
    res = client.complete("sys", "usr")
    assert res.content == "fallback ok"
    assert res.provider.startswith("gemini:")


def test_fallback_client_raises_when_all_fail() -> None:
    groq_err = GroqClient(
        api_key="k1",
        max_retries=0,
        transport=httpx.MockTransport(lambda req: httpx.Response(500, text="boom")),
    )
    client = FallbackLLMClient([groq_err])
    with pytest.raises(RuntimeError, match="All LLM providers failed"):
        client.complete("sys", "usr")
