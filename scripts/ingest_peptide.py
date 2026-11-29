"""Ingest research for any catalog peptide by slug.

Generalizes the original BPC-157 script. It reads the peptide's catalog record
to build a search query from its name and aliases, pulls PubMed and
ClinicalTrials.gov content, chunks and embeds it, and upserts into Qdrant.

Usage:
    python scripts/ingest_peptide.py --slug tb-500
    python scripts/ingest_peptide.py --slug cjc-1295 --limit 30
    python scripts/ingest_peptide.py --slug ipamorelin --reset   # rebuild collection first
"""

import argparse
import asyncio
import json
from pathlib import Path

from app.core.config import get_settings
from app.data_sources.clinical_trials import ClinicalTrialsClient
from app.data_sources.pubmed import PubMedClient
from app.ingestion.chunker import chunk_documents
from app.rag.vector_store import HybridVectorStore
from app.services.peptide_catalog import PeptideCatalog


def _query_terms(record) -> list[str]:
    """All names to search on: the primary name plus any aliases, de-duplicated."""
    terms = [record.primary_name, *record.aliases]
    seen: set[str] = set()
    ordered: list[str] = []
    for term in terms:
        key = term.lower()
        if key not in seen:
            seen.add(key)
            ordered.append(term)
    return ordered


def _pubmed_query(terms: list[str]) -> str:
    return " OR ".join(f'"{term}"[Title/Abstract]' for term in terms)


def _trials_query(terms: list[str]) -> str:
    return " OR ".join(f'"{term}"' for term in terms)


async def ingest(slug: str, reset: bool = False, limit: int = 20) -> None:
    settings = get_settings()
    record = PeptideCatalog().get(slug)  # raises KeyError if the slug is unknown
    terms = _query_terms(record)

    pubmed = PubMedClient(settings.ncbi_email, settings.ncbi_api_key)
    trials = ClinicalTrialsClient()

    pmids = await pubmed.search(_pubmed_query(terms), limit=limit)
    pubmed_docs = await pubmed.fetch(pmids, slug)
    trial_docs = await trials.search(_trials_query(terms), slug, limit=limit)
    documents = pubmed_docs + trial_docs
    chunks = chunk_documents(documents)

    Path("data/raw").mkdir(parents=True, exist_ok=True)
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    Path(f"data/raw/{slug}-documents.json").write_text(
        json.dumps([doc.model_dump() for doc in documents], indent=2)
    )
    Path(f"data/processed/{slug}-chunks.json").write_text(
        json.dumps([chunk.model_dump() for chunk in chunks], indent=2)
    )

    store = HybridVectorStore(settings)
    if reset:
        store.recreate_collection()
    store.upsert(chunks)
    print(f"[{slug}] indexed {len(chunks)} chunks from {len(documents)} source documents.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest research for a catalog peptide")
    parser.add_argument("--slug", required=True, help="peptide slug, e.g. tb-500")
    parser.add_argument("--reset", action="store_true", help="recreate the collection first")
    parser.add_argument("--limit", type=int, default=20, help="max records per source")
    args = parser.parse_args()
    asyncio.run(ingest(slug=args.slug, reset=args.reset, limit=args.limit))
