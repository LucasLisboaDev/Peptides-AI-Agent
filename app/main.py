from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.api.schemas import AskRequest, ProviderSearchRequest
from app.core.config import get_settings
from app.data_sources.clinical_trials import ClinicalTrialsClient
from app.data_sources.dailymed import DailyMedClient
from app.data_sources.pubmed import PubMedClient
from app.models.domain import AnswerResponse, PeptideRecord, ProviderSearchResult
from app.rag.pipeline import RagPipeline
from app.services.peptide_catalog import PeptideCatalog
from app.services.provider_finder import ProviderFinder

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.rag = RagPipeline(settings)
    app.state.provider_finder = ProviderFinder()
    app.state.catalog = PeptideCatalog()
    yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "phase": 1}


@app.get("/health/sources")
async def source_health() -> dict:
    pubmed = PubMedClient(settings.ncbi_email, settings.ncbi_api_key)
    trials = ClinicalTrialsClient()
    dailymed = DailyMedClient()
    results: dict[str, object] = {}
    try:
        results["pubmed"] = {"ok": True, "ids": await pubmed.search("BPC-157", limit=1)}
    except Exception as exc:
        results["pubmed"] = {"ok": False, "error": str(exc)}
    try:
        results["clinical_trials"] = {
            "ok": True,
            "count": len(await trials.search("BPC-157", "bpc-157", limit=1)),
        }
    except Exception as exc:
        results["clinical_trials"] = {"ok": False, "error": str(exc)}
    try:
        payload = await dailymed.health_check()
        results["dailymed"] = {"ok": True, "has_data": bool(payload)}
    except Exception as exc:
        results["dailymed"] = {"ok": False, "error": str(exc)}
    return results


@app.get("/peptides", response_model=list[PeptideRecord])
def list_peptides() -> list[PeptideRecord]:
    """Return every catalog peptide, for the gallery."""
    return app.state.catalog.list_all()


@app.get("/peptides/{slug}", response_model=PeptideRecord)
def get_peptide(slug: str) -> PeptideRecord:
    """Return a peptide's catalog record: status, evidence tier, claims, sources."""
    try:
        return app.state.catalog.get(slug)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/ask", response_model=AnswerResponse)
def ask(request: AskRequest) -> AnswerResponse:
    try:
        return app.state.rag.answer(request.question, request.peptide_slug)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"RAG pipeline failed: {exc}") from exc


@app.post("/providers/search", response_model=ProviderSearchResult)
async def providers_search(request: ProviderSearchRequest) -> ProviderSearchResult:
    """Find licensed clinicians by medical specialty and location.

    This is a specialty directory, not a peptide-prescriber list. A clinician
    evaluates the patient and decides what is appropriate.
    """
    try:
        return await app.state.provider_finder.find(
            specialty=request.specialty,
            state=request.state,
            city=request.city,
            postal_code=request.zip_code,
            limit=request.limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Provider lookup failed: {exc}") from exc
