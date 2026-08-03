import xml.etree.ElementTree as ET

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.models.domain import SourceDocument


class PubMedClient:
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

    def __init__(self, email: str, api_key: str | None = None, timeout: float = 30.0):
        self.email = email
        self.api_key = api_key
        self.timeout = timeout

    def _common_params(self) -> dict[str, str]:
        params = {"tool": "peptide-research-assistant", "email": self.email}
        if self.api_key:
            params["api_key"] = self.api_key
        return params

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    async def search(self, query: str, limit: int = 20) -> list[str]:
        params = self._common_params() | {
            "db": "pubmed",
            "term": query,
            "retmode": "json",
            "retmax": str(limit),
            "sort": "relevance",
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.BASE_URL}/esearch.fcgi", params=params)
            response.raise_for_status()
            return response.json()["esearchresult"]["idlist"]

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    async def fetch(self, pmids: list[str], peptide_slug: str) -> list[SourceDocument]:
        if not pmids:
            return []
        params = self._common_params() | {
            "db": "pubmed",
            "id": ",".join(pmids),
            "retmode": "xml",
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.BASE_URL}/efetch.fcgi", params=params)
            response.raise_for_status()
        return self._parse_xml(response.text, peptide_slug)

    def _parse_xml(self, xml_text: str, peptide_slug: str) -> list[SourceDocument]:
        root = ET.fromstring(xml_text)
        documents: list[SourceDocument] = []
        for article in root.findall(".//PubmedArticle"):
            pmid = article.findtext(".//PMID") or "unknown"
            title_node = article.find(".//ArticleTitle")
            title = "".join(title_node.itertext()).strip() if title_node is not None else "Untitled"
            abstract_parts = []
            for node in article.findall(".//Abstract/AbstractText"):
                label = node.attrib.get("Label")
                text = "".join(node.itertext()).strip()
                abstract_parts.append(f"{label}: {text}" if label else text)
            abstract = "\n".join(part for part in abstract_parts if part)
            if not abstract:
                continue
            documents.append(
                SourceDocument(
                    id=f"pubmed-{pmid}",
                    peptide_slug=peptide_slug,
                    source_type="pubmed",
                    title=title,
                    text=abstract,
                    url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                    external_id=pmid,
                    metadata={"database": "PubMed"},
                )
            )
        return documents
