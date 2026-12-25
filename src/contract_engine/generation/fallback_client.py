"""Failover wrapper that tries multiple LLMClient providers in priority order."""

from __future__ import annotations

import logging
from collections.abc import Sequence

from contract_engine.generation.base import LLMClient, LLMCompletionResult

logger = logging.getLogger(__name__)


class FallbackLLMClient:
    """Routes completion calls through ordered providers, failing over on error."""

    def __init__(self, clients: Sequence[LLMClient]) -> None:
        if not clients:
            raise ValueError("At least one LLMClient is required.")
        self._clients = list(clients)

    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.0,
        json_mode: bool = True,
    ) -> LLMCompletionResult:
        errors: list[str] = []
        for idx, client in enumerate(self._clients):
            try:
                return client.complete(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=temperature,
                    json_mode=json_mode,
                )
            except Exception as exc:
                name = type(client).__name__
                errors.append(f"{name}: {exc}")
                if idx < len(self._clients) - 1:
                    logger.warning("Provider %s failed (%s); failing over.", name, exc)
                    continue
        raise RuntimeError("All LLM providers failed: " + " | ".join(errors))
