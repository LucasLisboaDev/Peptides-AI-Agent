import asyncio

from app.data_sources.nppes import NppesClient
from app.data_sources.zip_geocoder import ZipGeocoder, zip5
from app.models.domain import ClinicianSpecialty, Provider, ProviderSearchResult
from app.services.geo import haversine_miles, jitter


class ProviderFinder:
    """Finds licensed clinicians by legitimate medical specialty and location.

    The specialty is a closed ClinicianSpecialty, so the finder can never be
    pointed at "whoever prescribes peptides." A clinician evaluates the patient
    and decides what is appropriate; the finder only helps them reach one.

    Location is driven by ZIP code when given: the finder looks up the ZIP, pulls
    clinicians in that area, pins each one by its own ZIP centroid (reliable, and
    never in the wrong state), ranks them by distance, and returns the closest.
    A state-only search still works, without distance ranking.
    """

    def __init__(
        self,
        client: NppesClient | None = None,
        zip_geocoder: ZipGeocoder | None = None,
    ):
        self.client = client or NppesClient()
        self.zip_geocoder = zip_geocoder or ZipGeocoder()

    async def _zip_centroids(self, zips: set[str]) -> dict[str, dict | None]:
        """Look up a set of ZIPs concurrently, returning {zip: {lat,lng,...}|None}."""
        ordered = [z for z in zips if z]
        results = await asyncio.gather(*(self.zip_geocoder.lookup(z) for z in ordered))
        return dict(zip(ordered, results))

    def _place(self, provider: Provider, loc: dict, center: dict | None) -> None:
        dlat, dlng = jitter(provider.npi)
        provider.latitude = loc["lat"] + dlat
        provider.longitude = loc["lng"] + dlng
        if center:
            provider.distance_miles = round(
                haversine_miles(center["lat"], center["lng"], loc["lat"], loc["lng"]), 1
            )

    async def find(
        self,
        specialty: ClinicianSpecialty,
        state: str | None = None,
        city: str | None = None,
        postal_code: str | None = None,
        limit: int = 5,
    ) -> ProviderSearchResult:
        center: dict | None = None
        search_state = state.upper().strip() if state else None
        search_city = city.strip() if city else None

        if postal_code:
            center = await self.zip_geocoder.lookup(postal_code)
            if center is None:
                raise ValueError(f"Could not locate ZIP code {postal_code}.")
            search_state = center["state"]
            search_city = center["city"]

        if not search_state:
            raise ValueError("Provide a ZIP code or a state.")

        # When ranking by distance, pull a wider pool to rank; otherwise just limit.
        pool = max(limit * 5, 40) if center else limit
        providers = await self.client.search(
            specialty=specialty, state=search_state, city=search_city, limit=pool
        )
        # If a ZIP's city filter found nothing, fall back to a state-wide search.
        if center and not providers:
            providers = await self.client.search(
                specialty=specialty, state=search_state, limit=pool
            )

        # Pin everything by ZIP centroid (one lookup per unique ZIP).
        unique = {zip5(p.postal_code) for p in providers}
        unique.discard(None)
        centroids = await self._zip_centroids(unique)
        for p in providers:
            loc = centroids.get(zip5(p.postal_code))
            if loc:
                self._place(p, loc, center)

        if center:
            located = [p for p in providers if p.distance_miles is not None]
            located.sort(key=lambda p: p.distance_miles)
            providers = located[:limit]
        else:
            providers = providers[:limit]

        return ProviderSearchResult(
            specialty=specialty,
            state=search_state,
            city=search_city,
            zip_code=zip5(postal_code) if postal_code else None,
            center_lat=center["lat"] if center else None,
            center_lng=center["lng"] if center else None,
            count=len(providers),
            providers=list(providers),
        )
