# Phase 1 Next Steps Checklist

- [ ] Install dependencies and copy `.env.example` to `.env`.
- [ ] Put a real contact email in `NCBI_EMAIL`.
- [ ] Run `python scripts/check_sources.py`.
- [ ] Run `pytest`.
- [ ] Ingest BPC-157 with `python scripts/ingest_bpc157.py --reset`.
- [ ] Run five test questions and inspect the retrieved citations.
- [ ] Add aliases to the ingestion query and compare results.
- [ ] Replace the reranker placeholder with a real cross-encoder scoring implementation.
- [ ] Implement a MedCPT adapter with separate query/document encoders.
- [ ] Add LangSmith trace spans for retrieval, reranking, and generation.
- [ ] Create a 20–30 question evaluation dataset.
- [ ] Record RAGAS baseline metrics.
- [ ] Add one FDA-approved peptide to exercise DailyMed label ingestion.
- [ ] Write the Phase 1 debrief before beginning Phase 2.
