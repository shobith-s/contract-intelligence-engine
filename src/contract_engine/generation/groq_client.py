"""Minimal OpenAI-compatible Groq REST client with retry/backoff and usage tracking."""

from __future__ import annotations

import time
from dataclasses import dataclass

import httpx

GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"


@dataclass(frozen=True)
class LLMCompletionResult:
    """Raw completion text plus token usage and latency metadata."""

    content: str
    prompt_tokens: int
    completion_tokens: int
    latency_ms: float


class GroqAPIError(RuntimeError):
    """Raised when the Groq API returns a non-retryable error or exhausts retries."""


class GroqClient:
    """Lightweight Groq Chat Completions client using httpx."""

    def __init__(
        self,
        api_key: str,
        model: str = "openai/gpt-oss-20b",
        timeout_seconds: int = 30,
        max_retries: int = 3,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        if not api_key:
            raise ValueError("GROQ_API_KEY is required.")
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
        """Send a chat completion request with exponential backoff on 429/5xx."""
        payload: dict[str, object] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        last_error: str = ""
        with httpx.Client(timeout=self.timeout_seconds, transport=self._transport) as client:
            for attempt in range(self.max_retries + 1):
                t0 = time.perf_counter()
                try:
                    resp = client.post(GROQ_CHAT_URL, json=payload, headers=headers)
                except (httpx.TransportError, httpx.TimeoutException) as exc:
                    last_error = f"{type(exc).__name__}: {exc}"
                    if attempt < self.max_retries:
                        time.sleep(min(2.0**attempt, 16.0))
                        continue
                    raise GroqAPIError(f"Groq network error: {last_error}") from exc

                elapsed_ms = (time.perf_counter() - t0) * 1000.0

                if resp.status_code == 200:
                    data = resp.json()
                    usage = data.get("usage", {})
                    content = data["choices"][0]["message"]["content"]
                    return LLMCompletionResult(
                        content=content,
                        prompt_tokens=int(usage.get("prompt_tokens", 0)),
                        completion_tokens=int(usage.get("completion_tokens", 0)),
                        latency_ms=elapsed_ms,
                    )

                last_error = f"HTTP {resp.status_code}: {resp.text[:300]}"
                if resp.status_code in {429, 500, 502, 503, 504} and attempt < self.max_retries:
                    retry_after = resp.headers.get("Retry-After")
                    delay = (
                        float(retry_after)
                        if retry_after and retry_after.replace(".", "", 1).isdigit()
                        else min(2.0**attempt, 16.0)
                    )
                    time.sleep(delay)
                    continue

                raise GroqAPIError(f"Groq API error: {last_error}")

        raise GroqAPIError(f"Groq API failed after retries: {last_error}")
