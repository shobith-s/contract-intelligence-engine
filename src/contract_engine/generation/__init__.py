"""LLM client and grounded Q&A pipeline."""

from contract_engine.generation.base import LLMClient, LLMCompletionResult
from contract_engine.generation.fallback_client import FallbackLLMClient
from contract_engine.generation.gemini_client import GeminiAPIError, GeminiClient
from contract_engine.generation.groq_client import GroqAPIError, GroqClient
from contract_engine.generation.grounding import apply_grounding_gate, verify_quote_in_chunk
from contract_engine.generation.qa_pipeline import answer_question

__all__ = [
    "FallbackLLMClient",
    "GeminiAPIError",
    "GeminiClient",
    "GroqAPIError",
    "GroqClient",
    "LLMClient",
    "LLMCompletionResult",
    "answer_question",
    "apply_grounding_gate",
    "verify_quote_in_chunk",
]
