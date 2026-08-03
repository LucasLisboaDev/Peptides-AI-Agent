import re

from app.core.config import Settings


class Reranker:
    """Transparent lexical reranker for the starter.

    It deliberately uses a simple term-overlap score so Phase 1 runs without another
    large model. Replace this class with a validated biomedical cross-encoder and
    compare evaluation metrics before keeping the change.
    """

    def __init__(self, settings: Settings):
        self.settings = settings

    @staticmethod
    def _terms(text: str) -> set[str]:
        return set(re.findall(r"[a-zA-Z0-9-]+", text.lower()))

    def rerank(self, query: str, candidates: list[dict], limit: int = 5) -> list[dict]:
        query_terms = self._terms(query)
        scored = []
        for candidate in candidates:
            document_terms = self._terms(candidate.get("text", ""))
            overlap = len(query_terms & document_terms) / max(len(query_terms), 1)
            hybrid_score = float(candidate.get("score", 0.0))
            scored.append((overlap, hybrid_score, candidate))
        scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return [candidate for _, _, candidate in scored[:limit]]
