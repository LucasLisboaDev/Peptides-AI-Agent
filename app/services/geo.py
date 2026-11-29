import math

_EARTH_MILES = 3958.7613


def haversine_miles(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Great-circle distance between two points, in miles."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlam / 2) ** 2
    return _EARTH_MILES * 2 * math.asin(math.sqrt(a))


def jitter(npi: str, scale: float = 0.012) -> tuple[float, float]:
    """Small deterministic offset so providers sharing a ZIP don't stack on one pin.

    Derived from the NPI, so a provider always lands in the same spot. ~0.5-1 mile.
    """
    h = sum(ord(c) for c in npi) if npi else 0
    dlat = ((h % 100) / 100 - 0.5) * scale
    dlng = (((h // 100) % 100) / 100 - 0.5) * scale
    return dlat, dlng
