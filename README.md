# Peptide Research Assistant — Phase 1 Starter

This repository implements the **first vertical slice** from the Phase 0 scope: ingest evidence about one peptide, index it, retrieve relevant passages, and return an answer with citations.

> Educational information only. This project must not provide dosing, diagnosis, personalized treatment, or supplier guidance.

## What works in this starter

- Checks PubMed, ClinicalTrials.gov, and DailyMed connectivity.
- Searches PubMed and ClinicalTrials.gov for BPC-157.
- Normalizes external records into one internal `SourceDocument` model.
- Breaks long documents into overlapping chunks.
- Stores dense and sparse vectors in Qdrant.
- Uses Reciprocal Rank Fusion for hybrid retrieval.
- Applies a reranking stage with a safe fallback.
- Generates an LLM answer when an OpenAI key is present.
- Produces an extractive, cited fallback without an LLM key.
- Exposes `/health`, `/health/sources`, and `/ask` through FastAPI.
- Includes starter unit tests.

## 1. Install

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Change `NCBI_EMAIL` in `.env` to your real email. An NCBI API key is optional for this small demo.

## 2. Verify the public data sources

```bash
python scripts/check_sources.py
```

This does not ingest anything. It only proves that each external API responds.

## 3. Ingest BPC-157

```bash
python scripts/ingest_bpc157.py --reset --limit 20
```

The first run downloads embedding models and can be slower. The default uses local Qdrant storage in `.qdrant/`, so Docker is not required.

## 4. Ask a question from the command line

```bash
python scripts/ask.py "What does the human evidence show for BPC-157?"
```

Without `OPENAI_API_KEY`, the program returns a simple extractive answer. With a key, it uses grounded generation.

## 5. Start the API

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation at `http://127.0.0.1:8000/docs`.

Example request:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"What research exists for BPC-157?","peptide_slug":"bpc-157"}'
```

## 6. Run tests

```bash
pytest
```

## Important implementation note: MedCPT

The scope selects MedCPT for biomedical retrieval. This starter defaults to `all-MiniLM-L6-v2` so a beginner can run the complete pipeline on a laptop. After the vertical slice works, add a dedicated MedCPT query encoder and document encoder adapter. MedCPT uses different encoders for queries and documents, so changing only the model name is not sufficient.

## Repository map

```text
app/core/           configuration
app/data_sources/   external API clients
app/models/         shared data contracts
app/ingestion/      chunking and preprocessing
app/rag/            vector store, reranking, generation, pipeline
app/services/       peptide metadata catalog
scripts/            commands you run manually
data/peptides/      updateable structured peptide records
tests/              automated checks
docs/               beginner engineering explanations
```

## Phase 1 definition of done

1. One seeded peptide can be ingested end to end.
2. A question retrieves relevant evidence using hybrid search.
3. The answer contains traceable citations.
4. The regulatory status and evidence tier come from structured metadata.
5. Baseline retrieval and generation metrics are recorded.

The starter completes items 1–4 structurally. You still need to run it with live APIs, inspect retrieval quality, and record the RAGAS baseline for item 5.
