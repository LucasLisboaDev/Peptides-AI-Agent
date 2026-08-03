# Complete Project Roadmap — Beginner Friendly

## Phase 0: Scope and compliance design

**Purpose:** Decide what the system is allowed to do before writing code.

Engineering concepts:

- product requirements define expected behavior;
- non-functional requirements cover safety, reliability, traceability, and performance;
- data modeling defines the peptide schema;
- threat and risk modeling identifies dangerous requests and failure modes;
- scope control prevents an endless first release.

Output: the product charter, schemas, source list, safety boundaries, and phase plan.

## Phase 1: RAG core

**Purpose:** Build a cited evidence-answering pipeline.

Engineering concepts:

- ETL: extract from APIs, transform into normalized documents, load into Qdrant;
- embeddings: numeric semantic representations;
- dense retrieval: meaning-based search;
- sparse retrieval: exact-token search;
- hybrid search: combines semantic and lexical retrieval;
- reranking: improves ordering of retrieved passages;
- grounding: restricts generation to retrieved evidence;
- citations: preserve provenance;
- observability: traces each pipeline step;
- evaluation: measures retrieval and answer quality.

Done when one or more seeded peptides return grounded cited answers and a baseline is recorded.

## Phase 2: Safety layer

**Purpose:** Make the medical-information boundary enforceable and testable.

Engineering concepts:

- intent classification identifies dosing, diagnosis, personal recommendation, and sourcing requests;
- deterministic rules catch obvious high-risk phrases;
- model classification handles flexible language;
- defense in depth uses multiple controls rather than trusting one prompt;
- refusal templates decline unsafe specifics while providing safe educational direction;
- policy testing uses adversarial prompt datasets;
- CI quality gates block deployment when safety scores regress;
- versioned metadata allows regulatory changes without rebuilding the corpus.

Done when the refusal battery, citation checks, regulatory-status checks, and evidence-tier checks meet targets.

## Phase 3: Provider MCP server

**Purpose:** Route users from information to qualified professional help.

Engineering concepts:

- tool calling lets the language model request structured operations;
- MCP standardizes how tools expose capabilities and schemas;
- API wrappers isolate NPPES details from the chatbot;
- taxonomy codes represent clinician specialties;
- geospatial filtering ranks providers by location and radius;
- input validation protects external services;
- caching reduces repeated API requests;
- LangGraph routing selects the knowledge path or provider path;
- structured output makes provider cards reliable.

Done when a location and specialty query returns structured, relevant providers.

## Phase 4: Frontend and deployment

**Purpose:** Turn backend capabilities into a usable public product.

Engineering concepts:

- React components create reusable interface pieces;
- client-server architecture separates UI from backend logic;
- API state handles loading, success, and errors;
- citation rendering makes sources inspectable;
- status badges communicate structured metadata;
- maps visualize provider results;
- accessibility supports keyboard, screen-reader, and contrast needs;
- CORS controls which websites may call the API;
- environment-based deployment config separates development and production;
- Vercel hosts the frontend, while Railway hosts the backend.

Done when the full deployed flow works from question to cited answer or provider results.

## Phase 5: Hardening and portfolio documentation

**Purpose:** Make the system maintainable, measurable, and presentable.

Engineering concepts:

- CI runs tests and evaluations on every change;
- regression testing detects behavior that became worse;
- load testing measures latency and capacity;
- monitoring and alerts detect production failures;
- dependency and secret scanning reduce security risk;
- data freshness jobs update evidence and regulatory records;
- architecture decision records explain why choices were made;
- reproducibility lets another engineer run the project;
- portfolio storytelling connects technical decisions to measurable outcomes.

Done when the repository, evaluation report, architecture write-up, and deployed demo are publishable.
