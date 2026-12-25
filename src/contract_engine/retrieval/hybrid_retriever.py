"""Pure-Python Hybrid Retriever combining BM25, char n-gram TF-IDF, and RRF."""

from __future__ import annotations

import math
import re
from collections import Counter

from rank_bm25 import BM25Okapi

from contract_engine.retrieval.query_expander import expand_legal_query, is_preamble_query
from contract_engine.schemas import RetrievedChunk, TextChunk

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_WS_RE = re.compile(r"\s+")


def _tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def _char_ngrams(text: str, n_min: int = 3, n_max: int = 5) -> Counter[str]:
    normalized = _WS_RE.sub(" ", text.lower()).strip()
    counts: Counter[str] = Counter()
    for n in range(n_min, n_max + 1):
        for i in range(max(0, len(normalized) - n + 1)):
            gram = normalized[i : i + n]
            if gram.strip():
                counts[gram] += 1
    return counts


class _CharNgramIndex:
    """Lightweight pure-Python TF-IDF cosine similarity over character n-grams."""

    def __init__(self, texts: list[str]) -> None:
        self._doc_vecs: list[dict[str, float]] = []
        self._idf: dict[str, float] = {}
        n_docs = len(texts)
        if n_docs == 0:
            return

        doc_freqs: Counter[str] = Counter()
        raw_tfs: list[Counter[str]] = []
        for text in texts:
            tf = _char_ngrams(text)
            raw_tfs.append(tf)
            for gram in tf:
                doc_freqs[gram] += 1

        self._idf = {
            gram: math.log((1.0 + n_docs) / (1.0 + df)) + 1.0
            for gram, df in doc_freqs.items()
        }

        for tf in raw_tfs:
            vec: dict[str, float] = {}
            norm_sq = 0.0
            for gram, count in tf.items():
                w = (1.0 + math.log(count)) * self._idf[gram]
                vec[gram] = w
                norm_sq += w * w
            norm = math.sqrt(norm_sq) or 1.0
            self._doc_vecs.append({g: w / norm for g, w in vec.items()})

    def score_all(self, query: str) -> list[float]:
        if not self._doc_vecs:
            return []
        q_tf = _char_ngrams(query)
        q_vec: dict[str, float] = {}
        norm_sq = 0.0
        for gram, count in q_tf.items():
            idf = self._idf.get(gram)
            if idf is None:
                continue
            w = (1.0 + math.log(count)) * idf
            q_vec[gram] = w
            norm_sq += w * w
        q_norm = math.sqrt(norm_sq) or 1.0
        q_vec = {g: w / q_norm for g, w in q_vec.items()}

        scores: list[float] = []
        for d_vec in self._doc_vecs:
            dot = sum(q_w * d_vec.get(gram, 0.0) for gram, q_w in q_vec.items())
            scores.append(dot)
        return scores


class HybridRetriever:
    """Combines BM25 + char n-gram TF-IDF via Reciprocal Rank Fusion (RRF)."""

    def __init__(
        self,
        chunks: list[TextChunk],
        use_query_expansion: bool = True,
        use_preamble_boost: bool = True,
        rrf_k: int = 60,
    ) -> None:
        self._chunks = chunks
        self._use_query_expansion = use_query_expansion
        self._use_preamble_boost = use_preamble_boost
        self._rrf_k = rrf_k

        tokenized = [_tokenize(c.text) for c in chunks]
        self._bm25 = BM25Okapi(tokenized) if chunks else None
        self._ngram_index = _CharNgramIndex([c.text for c in chunks])

    def retrieve(self, query: str, top_k: int = 5) -> list[RetrievedChunk]:
        if not self._chunks or self._bm25 is None or top_k <= 0:
            return []

        effective_query = expand_legal_query(query) if self._use_query_expansion else query

        bm25_scores = self._bm25.get_scores(_tokenize(effective_query))
        ngram_scores = self._ngram_index.score_all(effective_query)

        bm25_order = sorted(
            range(len(self._chunks)),
            key=lambda i: float(bm25_scores[i]),
            reverse=True,
        )
        ngram_order = sorted(
            range(len(self._chunks)),
            key=lambda i: float(ngram_scores[i]),
            reverse=True,
        )

        rrf_scores: dict[int, float] = {i: 0.0 for i in range(len(self._chunks))}
        for rank, idx in enumerate(bm25_order, start=1):
            rrf_scores[idx] += 1.0 / (self._rrf_k + rank)
        for rank, idx in enumerate(ngram_order, start=1):
            rrf_scores[idx] += 1.0 / (self._rrf_k + rank)

        if self._use_preamble_boost and is_preamble_query(query):
            for idx, chunk in enumerate(self._chunks):
                if chunk.page_number == 1:
                    rrf_scores[idx] += 0.02

        ranked = sorted(rrf_scores.items(), key=lambda item: item[1], reverse=True)[:top_k]
        return [RetrievedChunk(chunk=self._chunks[i], score=score) for i, score in ranked]
