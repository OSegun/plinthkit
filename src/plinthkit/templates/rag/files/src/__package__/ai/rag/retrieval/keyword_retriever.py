"""Keyword retriever: a dependency-free baseline for RAG.

It ranks chunks by how many query words they contain. It is a useful baseline
to evaluate against before adding embeddings and a vector database, which
should beat it on the evaluation set before replacing it.
"""

import re
from dataclasses import dataclass

_WORD = re.compile(r"[a-z0-9]+")
_STOP_WORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "how",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "that",
        "the",
        "this",
        "to",
        "was",
        "what",
        "when",
        "where",
        "which",
        "who",
        "why",
        "with",
    }
)


def _terms(text: str) -> set[str]:
    return {word for word in _WORD.findall(text.lower()) if word not in _STOP_WORDS}


@dataclass(frozen=True)
class RetrievedChunk:
    """A chunk with its relevance score (share of query terms it contains)."""

    text: str
    score: float


class KeywordRetriever:
    """Rank chunks by overlap with the query's terms."""

    def __init__(self, chunks: list[str]) -> None:
        self._chunks = [(chunk, _terms(chunk)) for chunk in chunks]

    def retrieve(self, query: str, top_k: int = 3) -> list[RetrievedChunk]:
        """Return up to ``top_k`` chunks containing at least one query term, best first."""
        query_terms = _terms(query)
        if not query_terms or top_k <= 0:
            return []
        scored = [
            RetrievedChunk(text=chunk, score=len(query_terms & terms) / len(query_terms))
            for chunk, terms in self._chunks
        ]
        relevant = [item for item in scored if item.score > 0]
        return sorted(relevant, key=lambda item: item.score, reverse=True)[:top_k]
