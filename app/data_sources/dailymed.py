import httpx
from tenacity import retry, stop_after_attempt, wait_exponential


class DailyMedClient:
    BASE_URL = "https://dailymed.nlm.nih.gov/dailymed/services/v2"

    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    async def health_check(self) -> dict:
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.BASE_URL}/drugnames.json", params={"pagesize": 1})
            response.raise_for_status()
            return response.json()
