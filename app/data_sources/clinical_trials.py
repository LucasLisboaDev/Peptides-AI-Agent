import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.models.domain import SourceDocument


class ClinicalTrialsClient:
    BASE_URL = "https://clinicaltrials.gov/api/v2"

    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    async def search(self, query: str, peptide_slug: str, limit: int = 20) -> list[SourceDocument]:
        params = {
            "query.term": query,
            "pageSize": limit,
            "format": "json",
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.BASE_URL}/studies", params=params)
            response.raise_for_status()
            payload = response.json()

        documents: list[SourceDocument] = []
        for study in payload.get("studies", []):
            protocol = study.get("protocolSection", {})
            identification = protocol.get("identificationModule", {})
            status = protocol.get("statusModule", {})
            design = protocol.get("designModule", {})
            description = protocol.get("descriptionModule", {})
            nct_id = identification.get("nctId", "unknown")
            title = identification.get("briefTitle") or identification.get("officialTitle") or "Untitled trial"
            parts = [
                f"NCT ID: {nct_id}",
                f"Overall status: {status.get('overallStatus', 'Unknown')}",
                f"Phases: {', '.join(design.get('phases', [])) or 'Not provided'}",
                f"Study type: {design.get('studyType', 'Unknown')}",
                description.get("briefSummary", ""),
                description.get("detailedDescription", ""),
            ]
            text = "\n".join(part for part in parts if part)
            documents.append(
                SourceDocument(
                    id=f"clinicaltrials-{nct_id}",
                    peptide_slug=peptide_slug,
                    source_type="clinicaltrials",
                    title=title,
                    text=text,
                    url=f"https://clinicaltrials.gov/study/{nct_id}",
                    external_id=nct_id,
                    metadata={"overall_status": status.get("overallStatus")},
                )
            )
        return documents
