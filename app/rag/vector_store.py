from qdrant_client import QdrantClient, models
from qdrant_client.models import Document

from app.core.config import Settings
from app.models.domain import Chunk


class HybridVectorStore:
    """Qdrant wrapper using dense semantic vectors plus sparse BM25 vectors."""

    def __init__(self, settings: Settings):
        self.settings = settings
        if settings.qdrant_mode == "remote":
            if not settings.qdrant_url:
                raise ValueError("QDRANT_URL is required when QDRANT_MODE=remote")
            self.client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)
        else:
            self.client = QdrantClient(path=str(settings.qdrant_local_path))

    def ensure_collection(self) -> None:
        if self.client.collection_exists(self.settings.qdrant_collection):
            return
        dense_size = len(self.client.get_embedding_size(self.settings.dense_model)) if False else 384
        self.client.create_collection(
            collection_name=self.settings.qdrant_collection,
            vectors_config={
                "dense": models.VectorParams(size=dense_size, distance=models.Distance.COSINE)
            },
            sparse_vectors_config={"sparse": models.SparseVectorParams()},
        )

    def recreate_collection(self) -> None:
        if self.client.collection_exists(self.settings.qdrant_collection):
            self.client.delete_collection(self.settings.qdrant_collection)
        self.ensure_collection()

    def upsert(self, chunks: list[Chunk]) -> None:
        self.ensure_collection()
        points = []
        for chunk in chunks:
            points.append(
                models.PointStruct(
                    id=chunk.id,
                    vector={
                        "dense": Document(text=chunk.text, model=self.settings.dense_model),
                        "sparse": Document(text=chunk.text, model=self.settings.sparse_model),
                    },
                    payload=chunk.model_dump(),
                )
            )
        if points:
            self.client.upsert(self.settings.qdrant_collection, points=points, wait=True)

    def search(self, query: str, peptide_slug: str | None = None, limit: int = 8) -> list[dict]:
        query_filter = None
        if peptide_slug:
            query_filter = models.Filter(
                must=[models.FieldCondition(key="peptide_slug", match=models.MatchValue(value=peptide_slug))]
            )
        results = self.client.query_points(
            collection_name=self.settings.qdrant_collection,
            prefetch=[
                models.Prefetch(
                    query=Document(text=query, model=self.settings.dense_model),
                    using="dense",
                    limit=max(limit * 3, 20),
                    filter=query_filter,
                ),
                models.Prefetch(
                    query=Document(text=query, model=self.settings.sparse_model),
                    using="sparse",
                    limit=max(limit * 3, 20),
                    filter=query_filter,
                ),
            ],
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            limit=limit,
            with_payload=True,
        ).points
        return [{"score": point.score, **(point.payload or {})} for point in results]
