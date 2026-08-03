from app.core.config import Settings
from app.models.domain import AnswerResponse
from app.rag.generator import GroundedGenerator
from app.rag.reranker import Reranker
from app.rag.vector_store import HybridVectorStore
from app.services.peptide_catalog import PeptideCatalog


class RagPipeline:
    def __init__(self, settings: Settings):
        self.catalog = PeptideCatalog()
        self.store = HybridVectorStore(settings)
        self.reranker = Reranker(settings)
        self.generator = GroundedGenerator(settings)

    def answer(self, question: str, peptide_slug: str) -> AnswerResponse:
        peptide = self.catalog.get(peptide_slug)
        candidates = self.store.search(question, peptide_slug=peptide_slug, limit=10)
        reranked = self.reranker.rerank(question, candidates, limit=5)
        answer, citations = self.generator.generate(question, peptide, reranked)
        return AnswerResponse(
            answer=answer,
            citations=citations,
            regulatory_status=peptide.regulatory_status,
            evidence_tier=peptide.evidence_tier,
        )
