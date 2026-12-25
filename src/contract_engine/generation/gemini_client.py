"""Minimal Google Gemini REST client with retry/backoff and JSON mode."""

from __future__ import annotations

import time

import httpx

from contract_engine.generation.base import LLMCompletionResult

_GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiAPIError(RuntimeError):
    """Raised when the Gemini API returns a non-retryable error or exhausts retries."""


class GeminiClient:
    """Lightweight Gemini generateContent client using httpx."""

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-3.5-flash-lite",
        timeout_seconds: int = 30,
        max_retries: int = 2,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        if not api_key:
            raise ValueError("GEMINI_API_KEY is required.")
        self.api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self._transport = transport

    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.0,
        json_mode: bool = True,
    ) -> LLMCompletionResult:
        url = f"{_GEMINI_BASE_URL}/{self.model}:generateContent?key={self.api_key}"
        generation_config: dict[str, object] = {"temperature": temperature}
        if json_mode:
            generation_config["responseMimeType"] = "application/json"

        payload: dict[str, object] = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": generation_config,
        }

        last_error = ""
        with httpx.Client(timeout=self.timeout_seconds, transport=self._transport) as client:
            for attempt in range(self.max_retries + 1):
                t0 = time.perf_counter()
                try:
                    resp = client.post(url, json=payload)
                except (httpx.TransportError, httpx.TimeoutException) as exc:
                    last_error = f"{type(exc).__name__}: {exc}"
                    if attempt < self.max_retries:
                        time.sleep(min(2.0**attempt, 8.0))
                        continue
                    raise GeminiAPIError(f"Gemini network error: {last_error}") from exc

                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                if resp.status_code == 200:
                    data = resp.json()
                    text = data["candidates"][0]["content"]["parts"][0]["text"]
                    usage = data.get("usageMetadata", {})
                    return LLMCompletionResult(
                        content=text,
                        prompt_tokens=int(usage.get("promptTokenCount", 0)),
                        completion_tokens=int(usage.get("candidatesTokenCount", 0)),
                        latency_ms=elapsed_ms,
                        provider=f"gemini:{self.model}",
                    )

                last_error = f"HTTP {resp.status_code}: {resp.text[:300]}"
                if resp.status_code in {429, 500, 502, 503, 504} and attempt < self.max_retries:
                    time.sleep(min(2.0**attempt, 8.0))
                    continue
                raise GeminiAPIError(f"Gemini API error: {last_error}")

        raise GeminiAPIError(f"Gemini API failed after retries: {last_error}")
