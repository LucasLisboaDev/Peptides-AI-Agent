import argparse
import asyncio
import json
from pathlib import Path

from app.core.config import get_settings
from app.data_sources.clinical_trials import ClinicalTrialsClient
from app.data_sources.pubmed import PubMedClient
from app.ingestion.chunker import chunk_documents
from app.rag.vector_store import HybridVectorStore


async def ingest(reset: bool = False, limit: int = 20) -> None:
    settings = get_settings()
    pubmed = PubMedClient(settings.ncbi_email, settings.ncbi_api_key)
    trials = ClinicalTrialsClient()

    pmids = await pubmed.search('("BPC 157"[Title/Abstract] OR "BPC-157"[Title/Abstract])', limit=limit)
    pubmed_docs = await pubmed.fetch(pmids, "bpc-157")
    trial_docs = await trials.search('"BPC-157" OR "BPC 157"', "bpc-157", limit=limit)
    documents = pubmed_docs + trial_docs
    chunks = chunk_documents(documents)

    Path("data/raw").mkdir(parents=True, exist_ok=True)
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    Path("data/raw/bpc-157-documents.json").write_text(
        json.dumps([doc.model_dump() for doc in documents], indent=2)
    )
    Path("data/processed/bpc-157-chunks.json").write_text(
        json.dumps([chunk.model_dump() for chunk in chunks], indent=2)
    )

    store = HybridVectorStore(settings)
    if reset:
        store.recreate_collection()
    store.upsert(chunks)
    print(f"Indexed {len(chunks)} chunks from {len(documents)} source documents.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    asyncio.run(ingest(reset=args.reset, limit=args.limit))
