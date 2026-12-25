"""Chunking and retrieval modules."""

from contract_engine.retrieval.base import Retriever
from contract_engine.retrieval.bm25_retriever import BM25Retriever
from contract_engine.retrieval.chunker import chunk_document
from contract_engine.retrieval.cross_ref import CrossRefRetriever, extract_section_refs
from contract_engine.retrieval.hybrid_retriever import HybridRetriever
from contract_engine.retrieval.query_expander import expand_legal_query

__all__ = [
    "BM25Retriever",
    "CrossRefRetriever",
    "HybridRetriever",
    "Retriever",
    "chunk_document",
    "expand_legal_query",
    "extract_section_refs",
]
