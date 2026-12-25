"""Shared LLMClient protocol for provider-agnostic generation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class LLMCompletionResult:
    """Raw completion text plus token usage, latency, and provider metadata."""

    content: str
    prompt_tokens: int
    completion_tokens: int
    latency_ms: float
    provider: str = "unknown"


class LLMClient(Protocol):
    """Interface implemented by all hosted LLM clients."""

    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.0,
        json_mode: bool = True,
    ) -> LLMCompletionResult:
        """Generate a completion for the given system and user prompts."""
        ...
