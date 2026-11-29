import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.models.domain import ClinicianSpecialty, Provider


# Each allowed specialty maps to an NUCC taxonomy description the NPPES API
# understands. A trailing "*" is an NPPES wildcard, which catches the sub
# varieties (for example the several "Sports Medicine" taxonomies). This mapping
# is the only taxonomy the finder will ever query, by design.
SPECIALTY_TAXONOMY: dict[ClinicianSpecialty, str] = {
    ClinicianSpecialty.ENDOCRINOLOGY: "Endocrinology*",
    ClinicianSpecialty.SPORTS_MEDICINE: "Sports Medicine*",
    ClinicianSpecialty.PHYSICAL_MEDICINE_REHAB: "Physical Medicine*",
    ClinicianSpecialty.FAMILY_MEDICINE: "Family Medicine",
    ClinicianSpecialty.INTERNAL_MEDICINE: "Internal Medicine",
}

SPECIALTY_LABEL: dict[ClinicianSpecialty, str] = {
    ClinicianSpecialty.ENDOCRINOLOGY: "Endocrinology",
    ClinicianSpecialty.SPORTS_MEDICINE: "Sports Medicine",
    ClinicianSpecialty.PHYSICAL_MEDICINE_REHAB: "Physical Medicine & Rehabilitation",
    ClinicianSpecialty.FAMILY_MEDICINE: "Family Medicine",
    ClinicianSpecialty.INTERNAL_MEDICINE: "Internal Medicine",
}


def _format_name(basic: dict) -> tuple[str, str]:
    """Return (display_name, entity_type) from an NPPES 'basic' block."""
    org = basic.get("organization_name")
    if org:
        return org.strip(), "organization"
    first = (basic.get("first_name") or "").strip()
    last = (basic.get("last_name") or "").strip()
    name = " ".join(part for part in [first, last] if part) or "Unnamed provider"
    return name, "individual"


def _pick_address(addresses: list[dict]) -> dict:
    """Prefer the practice LOCATION address over the mailing one."""
    for address in addresses:
        if address.get("address_purpose") == "LOCATION":
            return address
    return addresses[0] if addresses else {}


def parse_providers(payload: dict) -> list[Provider]:
    """Turn a raw NPPES API payload into Provider records. Pure, so it is testable offline."""
    providers: list[Provider] = []
    for result in payload.get("results", []):
        basic = result.get("basic", {})
        name, entity_type = _format_name(basic)

        taxonomies = result.get("taxonomies", [])
        primary = next((t for t in taxonomies if t.get("primary")), None)
        primary_desc = primary.get("desc") if primary else None
        all_desc = [t.get("desc", "") for t in taxonomies if t.get("desc")]

        address = _pick_address(result.get("addresses", []))
        line = " ".join(
            part for part in [address.get("address_1", ""), address.get("address_2", "")] if part
        ).strip()

        npi = str(result.get("number", "")).strip()
        providers.append(
            Provider(
                npi=npi,
                name=name,
                entity_type=entity_type,
                credential=(basic.get("credential") or None),
                primary_specialty=primary_desc,
                specialties=all_desc,
                address_line=line,
                city=address.get("city", ""),
                state=address.get("state", ""),
                postal_code=address.get("postal_code", ""),
                phone=address.get("telephone_number"),
                profile_url=f"https://npiregistry.cms.hhs.gov/provider-view/{npi}" if npi else "",
            )
        )
    return providers


class NppesClient:
    """Client for the public NPPES / NPI Registry API (national provider directory)."""

    BASE_URL = "https://npiregistry.cms.hhs.gov/api"
    VERSION = "2.1"

    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8))
    async def search(
        self,
        specialty: ClinicianSpecialty,
        state: str,
        city: str | None = None,
        postal_code: str | None = None,
        limit: int = 20,
    ) -> list[Provider]:
        # specialty is a ClinicianSpecialty, so the taxonomy is always one of ours.
        params: dict[str, str] = {
            "version": self.VERSION,
            "taxonomy_description": SPECIALTY_TAXONOMY[specialty],
            "state": state.upper().strip(),
            "limit": str(min(max(limit, 1), 200)),
        }
        if city:
            params["city"] = city.strip()
        if postal_code:
            params["postal_code"] = postal_code.strip()

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(f"{self.BASE_URL}/", params=params)
            response.raise_for_status()
            payload = response.json()
        return parse_providers(payload)
