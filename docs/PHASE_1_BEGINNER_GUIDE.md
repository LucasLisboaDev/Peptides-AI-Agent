# Phase 1 Engineering Guide

## The main goal

Phase 1 builds the **RAG core**. RAG means Retrieval-Augmented Generation. Instead of asking an LLM to answer from memory, the system first retrieves evidence, then asks the model to answer only from that evidence.

The flow is:

```text
Question
  -> retrieve likely evidence
  -> rerank the evidence
  -> generate a grounded answer
  -> attach citations and metadata
```

This matters in healthcare because an answer that merely sounds confident is not enough. The system must show where each claim came from.

## 1. Vertical slice

A vertical slice is one small feature built through every layer. Here, BPC-157 travels through external APIs, normalization, chunking, embedding, Qdrant, retrieval, answer generation, and FastAPI.

Why start this way? It exposes integration problems early. Building twenty ingestion scripts before proving retrieval works would create more code but less certainty.

## 2. Data-source clients

A client is a small class responsible for communicating with one external service.

- `PubMedClient` performs `ESearch` to find PubMed IDs, then `EFetch` to download article metadata and abstracts.
- `ClinicalTrialsClient` searches the ClinicalTrials.gov API v2 and converts trial records into documents.
- `DailyMedClient` performs a connectivity check in this first slice. Approved-drug label ingestion is added when an approved peptide is seeded.

Important concepts:

**HTTP request:** a message sent to an API endpoint.

**Query parameters:** values added to the request, such as the search term and page size.

**JSON/XML parsing:** converting the API response into Python data.

**Timeout:** prevents the application from waiting forever.

**Retry with exponential backoff:** retries temporary failures, waiting longer after each failed attempt.

## 3. Normalization and data contracts

Every source has a different response shape. PubMed calls an identifier `PMID`; ClinicalTrials.gov calls it `NCT ID`. The application converts both into the same `SourceDocument` model.

This is called normalization. It reduces coupling: the rest of the pipeline does not need special logic for every external API.

Pydantic models act as data contracts. They validate that required fields exist and have the expected types.

## 4. Structured peptide metadata

Text chunks answer research questions, but stable product facts should live in structured records. The BPC-157 JSON file stores:

- aliases;
- regulatory status;
- evidence tier;
- safety flags;
- last-reviewed date.

This separation is important. A regulatory status can be updated by editing one record rather than re-embedding every research paper.

## 5. Chunking

Embedding an entire long paper as one vector often produces weak retrieval. Chunking divides text into smaller passages.

The starter uses overlapping character chunks. Overlap repeats a small part of the previous chunk so a sentence near a boundary does not lose context.

Tradeoff:

- chunks that are too large contain mixed topics;
- chunks that are too small lose meaning;
- more overlap preserves context but creates duplicate retrieval.

Later, benchmark token-based and section-aware chunking.

## 6. Embeddings

An embedding is a list of numbers representing meaning. Similar text tends to have vectors that are close together.

Dense embeddings are strong for semantic similarity. A question such as “Does it heal tendons?” may retrieve a passage using “tissue repair” even when the exact wording differs.

The scope selects MedCPT. MedCPT has separate query and document encoders, so it should be introduced through an explicit adapter after the lightweight pipeline is verified.

## 7. Sparse vectors and keyword matching

Sparse retrieval focuses on exact terms. This is valuable for names such as `BPC-157`, `PL 14736`, PMIDs, and technical terminology.

Dense search may understand meaning but blur exact drug names. Sparse search protects exact matching.

## 8. Hybrid retrieval

Hybrid retrieval runs dense and sparse search, then combines the rankings. Qdrant supports multiple named vectors in one point.

The starter uses Reciprocal Rank Fusion, or RRF. RRF rewards documents that rank highly in either search list without requiring the dense and sparse scores to be on the same scale.

## 9. Metadata filters

Each chunk includes `peptide_slug`. Retrieval filters by this value so a BPC-157 question does not accidentally retrieve semaglutide evidence.

This is an example of combining semantic search with structured database filtering.

## 10. Reranking

Initial retrieval optimizes recall: find a broad set that probably includes the right evidence. Reranking optimizes precision: reorder that set using a model that compares the query and each passage more carefully.

The starter includes the reranking boundary and a fallback. Before production, replace it with a tested biomedical cross-encoder or hosted reranking API and measure whether it improves context precision.

## 11. Grounded generation

The generator receives only:

- peptide metadata;
- the user question;
- retrieved passages with numbered sources.

The system prompt tells the model to use only that context and cite factual paragraphs. This is grounding.

Grounding reduces hallucination but does not eliminate it. Evaluation is still required.

## 12. Citation design

Each retrieved chunk carries its title, URL, source type, and external ID. The answer refers to sources with `[1]`, `[2]`, and so on, while the API returns a structured citation list.

The frontend will later render those references as clickable citation cards.

## 13. FastAPI

FastAPI turns Python functions into HTTP endpoints.

- `GET /health` proves the application is running.
- `GET /health/sources` checks upstream services.
- `POST /ask` runs the RAG pipeline.

Request and response schemas make the API predictable for the future React frontend.

## 14. Configuration and secrets

Settings are loaded from environment variables. The `.env` file is ignored by Git because API keys are secrets.

Configuration should change behavior without changing source code. For example, local Qdrant can be replaced with a hosted Qdrant URL.

## 15. Tests

The starter tests deterministic units:

- chunk creation;
- metadata loading;
- PubMed XML parsing.

Do not make every unit test call a live API. External APIs can be unavailable or change data, making tests flaky. Add mocked API tests and a separate integration-test command later.

## 16. Observability and LangSmith

Observability means seeing what happened during a run: the input, retrieved chunks, prompts, model output, latency, and errors.

The environment file includes LangSmith settings, but tracing is not forced into the starter before the core path runs. The next implementation step is to wrap ingestion, retrieval, reranking, and generation as named trace spans.

## 17. RAGAS baseline

RAGAS evaluates RAG behavior with metrics such as:

- faithfulness: whether claims are supported by context;
- answer relevancy: whether the answer addresses the question;
- context precision: how much retrieved context is useful;
- context recall: whether needed evidence was retrieved.

A baseline is the first recorded score. It is not expected to be perfect. It gives you a number to improve and protects against regressions.

## 18. What Phase 1 intentionally does not solve

The input safety classifier and complete refusal battery belong to Phase 2. The Phase 1 prompt already bans dosing and sourcing, but prompt instructions alone are not a sufficient safety layer.

The provider finder belongs to Phase 3. The frontend belongs to Phase 4. CI hardening and portfolio documentation belong to Phase 5.
