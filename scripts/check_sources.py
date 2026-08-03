import asyncio

from app.core.config import get_settings
from app.data_sources.clinical_trials import ClinicalTrialsClient
from app.data_sources.dailymed import DailyMedClient
from app.data_sources.pubmed import PubMedClient


async def main() -> None:
    settings = get_settings()
    pubmed = PubMedClient(settings.ncbi_email, settings.ncbi_api_key)
    trials = ClinicalTrialsClient()
    dailymed = DailyMedClient()

    pubmed_ids = await pubmed.search("BPC-157", limit=3)
    print(f"PubMed OK: {len(pubmed_ids)} IDs -> {pubmed_ids}")

    trial_docs = await trials.search("BPC-157", "bpc-157", limit=3)
    print(f"ClinicalTrials.gov OK: {len(trial_docs)} records")

    dailymed_payload = await dailymed.health_check()
    print(f"DailyMed OK: response keys -> {list(dailymed_payload)[:5]}")


if __name__ == "__main__":
    asyncio.run(main())
