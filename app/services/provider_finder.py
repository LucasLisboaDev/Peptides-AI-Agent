import asyncio

from app.data_sources.geocoder import CensusGeocoder
from app.data_sources.nppes import NppesClient
from app.models.domain import ClinicianSpecialty, Provider, ProviderSearchResult


class ProviderFinder:
    """Finds licensed clinicians by legitimate medical specialty and location.

    This service never takes a free-text specialty. The caller must choose a
    ClinicianSpecialty from the closed set, so the finder cannot be pointed at
    "whoever prescribes peptides." A clinician evaluates the patient and decides
    what is appropriate; the finder only helps them reach one.

    Results are geocoded best-effort so a map can place them. Geocoding failures
    are non-fatal: the provider still appears in the list without a pin.
    """

    def __init__(
        self,
        client: NppesClient | None = None,
        geocoder: CensusGeocoder | None = None,
    ):
        self.client = client or NppesClient()
        self.geocoder = geocoder or CensusGeocoder()

    async def _attach_coordinates(self, provider: Provider) -> Provider:
        parts = [provider.address_line, provider.city, provider.state, provider.postal_code]
        address = ", ".join(part for part in parts if part)
        if not address:
            return provider
        try:
            coords = await self.geocoder.geocode(address)
        except Exception:
            coords = None
        if coords:
            provider.latitude, provider.longitude = coords
        return provider

    async def find(
        self,
        specialty: ClinicianSpecialty,
        state: str,
        city: str | None = None,
        postal_code: str | None = None,
        limit: int = 20,
        geocode: bool = True,
    ) -> ProviderSearchResult:
        providers = await self.client.search(
            specialty=specialty,
            state=state,
            city=city,
            postal_code=postal_code,
            limit=limit,
        )
        if geocode and providers:
            providers = await asyncio.gather(
                *(self._attach_coordinates(p) for p in providers)
            )
        return ProviderSearchResult(
            specialty=specialty,
            state=state.upper().strip(),
            city=city,
            count=len(providers),
            providers=list(providers),
        )
