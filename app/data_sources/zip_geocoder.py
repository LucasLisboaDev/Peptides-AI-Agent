import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

# Zippopotam.us: free, no API key, maps a US ZIP to a place and coordinates.
# We use it two ways: to locate the user's ZIP (the search center) and to pin
# each provider by its own ZIP centroid, which is reliable and never lands in
# the wrong state the way flaky street-level geocoding can.
_BASE = "https://api.zippopotam.us/us"


def parse_zip(payload: dict) -> dict | None:
    """Return {lat, lng, city, state} from a Zippopotam response, or None.

    Pure, so it is unit-testable offline.
    """
    places = payload.get("places") or []
    if not places:
        return None
    p = places[0]
    try:
        lat = float(p["latitude"])
        lng = float(p["longitude"])
    except (KeyError, TypeError, ValueError):
        return None
    return {
        "lat": lat,
        "lng": lng,
        "city": p.get("place name", ""),
        "state": p.get("state abbreviation", ""),
    }


def zip5(value: str | None) -> str | None:
    """Normalize any ZIP-ish string to its 5-digit form, or None."""
    if not value:
        return None
    digits = "".join(c for c in value if c.isdigit())
    return digits[:5] if len(digits) >= 5 else None


class ZipGeocoder:
    def __init__(self, timeout: float = 15.0):
        self.timeout = timeout

    @retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
    async def lookup(self, zip_code: str) -> dict | None:
        z = zip5(zip_code)
        if not z:
            return None
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            resp = await client.get(f"{_BASE}/{z}")
            if resp.status_code == 404:
                return None
            resp.raise_for_status()
            return parse_zip(resp.json())
