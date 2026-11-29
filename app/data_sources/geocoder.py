import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

# US Census Bureau geocoder. Free, no API key, US addresses only, which matches
# the NPPES provider directory. We use the one-line-address endpoint and take
# the first match. Geocoding is best-effort: a provider that does not resolve
# simply comes back without coordinates and still shows in the list.
_BASE = "https://geocoding.geo.census.gov/geocoder/locations/onelineaddress"
_BENCHMARK = "Public_AR_Current"


def parse_coordinates(payload: dict) -> tuple[float, float] | None:
    """Return (lat, lng) from a Census geocoder response, or None if no match.

    Pure, so it is unit-testable offline. Census returns coordinates as
    x (longitude) and y (latitude).
    """
    matches = payload.get("result", {}).get("addressMatches", [])
    if not matches:
        return None
    coords = matches[0].get("coordinates", {})
    x, y = coords.get("x"), coords.get("y")
    if x is None or y is None:
        return None
    return (float(y), float(x))


class CensusGeocoder:
    def __init__(self, timeout: float = 20.0):
        self.timeout = timeout

    @retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
    async def geocode(self, one_line_address: str) -> tuple[float, float] | None:
        params = {"address": one_line_address, "benchmark": _BENCHMARK, "format": "json"}
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(_BASE, params=params)
            response.raise_for_status()
            return parse_coordinates(response.json())
