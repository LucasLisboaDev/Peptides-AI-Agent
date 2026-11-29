from app.data_sources.nppes import NppesClient
from app.models.domain import ClinicianSpecialty, ProviderSearchResult


class ProviderFinder:
    """Finds licensed clinicians by legitimate medical specialty and location.

    This service never takes a free-text specialty. The caller must choose a
    ClinicianSpecialty from the closed set, so the finder cannot be pointed at
    "whoever prescribes peptides." A clinician evaluates the patient and decides
    what is appropriate; the finder only helps them reach one.
    """

    def __init__(self, client: NppesClient | None = None):
        self.client = client or NppesClient()

    async def find(
        self,
        specialty: ClinicianSpecialty,
        state: str,
        city: str | None = None,
        postal_code: str | None = None,
        limit: int = 20,
    ) -> ProviderSearchResult:
        providers = await self.client.search(
            specialty=specialty,
            state=state,
            city=city,
            postal_code=postal_code,
            limit=limit,
        )
        return ProviderSearchResult(
            specialty=specialty,
            state=state.upper().strip(),
            city=city,
            count=len(providers),
            providers=providers,
        )
