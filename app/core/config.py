from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Peptide Research Assistant"
    environment: str = "development"

    qdrant_mode: str = "local"
    qdrant_path: str = ".qdrant"
    qdrant_url: str | None = None
    qdrant_api_key: str | None = None
    qdrant_collection: str = "peptide_chunks"

    dense_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    sparse_model: str = "Qdrant/bm25"
    rerank_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"

    ncbi_api_key: str | None = None
    ncbi_email: str = "replace-me@example.com"

    langsmith_tracing: bool = False
    langsmith_api_key: str | None = None
    langsmith_project: str = "peptide-phase1"

    # Comma-separated list of browser origins allowed to call the API.
    # Local dev covers the Vite dev server and preview. Add the deployed
    # frontend origin (the Vercel URL) here in production.
    cors_origins: str = "http://localhost:5173,http://localhost:4173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def qdrant_local_path(self) -> Path:
        return Path(self.qdrant_path)

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
