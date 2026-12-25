"""LLM client and grounded Q&A pipeline."""

from contract_engine.generation.groq_client import GroqClient, LLMCompletionResult
from contract_engine.generation.grounding import apply_grounding_gate, verify_quote_in_chunk
from contract_engine.generation.qa_pipeline import answer_question

__all__ = [
    "GroqClient",
    "LLMCompletionResult",
    "answer_question",
    "apply_grounding_gate",
    "verify_quote_in_chunk",
]
