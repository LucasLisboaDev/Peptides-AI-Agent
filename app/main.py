from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from app.api.schemas import AskRequest
from app.core.config import get_settings
from app.data_sources.clinical_trials import ClinicalTrialsClient
from app.data_sources.dailymed import DailyMedClient
from app.data_sources.pubmed import PubMedClient
from app.models.domain import AnswerResponse
from app.rag.pipeline import RagPipeline

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.rag = RagPipeline(settings)
    yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)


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


@app.post("/ask", response_model=AnswerResponse)
def ask(request: AskRequest) -> AnswerResponse:
    try:
        return app.state.rag.answer(request.question, request.peptide_slug)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"RAG pipeline failed: {exc}") from exc
