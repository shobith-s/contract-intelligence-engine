"""Single-contract Q&A pipeline combining retrieval and grounded generation."""

from __future__ import annotations

import json
import re

from contract_engine.generation.groq_client import GroqClient
from contract_engine.generation.grounding import apply_grounding_gate
from contract_engine.retrieval.base import Retriever
from contract_engine.schemas import QueryResponse, RetrievedChunk

_SYSTEM_PROMPT = """You are a careful contract analysis assistant.
Answer the user's question using ONLY the provided contract excerpts.
Rules:
1. If the excerpts do not explicitly contain the requested clause, date, obligation, or
   exception — even if a related topic is mentioned — you MUST set "is_not_found" to true,
   set "answer" to "Not found in the provided contract.", and set "citations" to [].
2. Do NOT answer "there is no X" or "the agreement does not mention X" with is_not_found=false.
   Absence of a requested provision means is_not_found=true.
3. Otherwise, give a concise, direct answer and cite the exact supporting clause text
   copied verbatim from the excerpts, referencing each excerpt's "chunk_id".
4. Always respond with valid JSON matching this schema:
{
  "answer": "string",
  "is_not_found": false,
  "citations": [
    {"chunk_id": "string", "clause_text": "exact quote from that chunk"}
  ]
}"""


def _format_context(retrieved: list[RetrievedChunk]) -> str:
    blocks: list[str] = []
    for item in retrieved:
        c = item.chunk
        sec = c.section_title or "Unknown Section"
        blocks.append(
            f"[chunk_id={c.chunk_id} | page={c.page_number} | section={sec}]\n{c.text}"
        )
    return "\n\n---\n\n".join(blocks)


def _parse_json_payload(raw: str) -> dict:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL).strip()
    return json.loads(cleaned)


def answer_question(
    question: str,
    retriever: Retriever,
    llm: GroqClient,
    top_k: int = 5,
) -> tuple[QueryResponse, dict[str, int]]:
    """Retrieve top-k chunks and generate a grounded QueryResponse with token stats."""
    retrieved = retriever.retrieve(question, top_k=top_k)
    if not retrieved:
        return (
            QueryResponse(
                question=question,
                answer="Not found in the provided contract.",
                is_not_found=True,
                citations=[],
                latency_ms=0.0,
            ),
            {"prompt_tokens": 0, "completion_tokens": 0},
        )

    chunk_map = {item.chunk.chunk_id: item.chunk for item in retrieved}
    context = _format_context(retrieved)
    user_prompt = f"Contract Excerpts:\n{context}\n\nQuestion: {question}"

    result = llm.complete(system_prompt=_SYSTEM_PROMPT, user_prompt=user_prompt, json_mode=True)
    token_usage = {
        "prompt_tokens": result.prompt_tokens,
        "completion_tokens": result.completion_tokens,
    }

    try:
        payload = _parse_json_payload(result.content)
    except json.JSONDecodeError:
        return (
            QueryResponse(
                question=question,
                answer="Not found in the provided contract.",
                is_not_found=True,
                citations=[],
                latency_ms=result.latency_ms,
            ),
            token_usage,
        )

    raw_not_found = bool(payload.get("is_not_found", False))
    raw_answer = str(payload.get("answer", ""))
    raw_citations = payload.get("citations") or []

    answer, is_not_found, citations = apply_grounding_gate(
        answer=raw_answer,
        is_not_found=raw_not_found,
        raw_citations=raw_citations,
        chunk_map=chunk_map,
    )

    return (
        QueryResponse(
            question=question,
            answer=answer,
            is_not_found=is_not_found,
            citations=citations,
            latency_ms=result.latency_ms,
        ),
        token_usage,
    )
