from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field, HttpUrl


class RegulatoryStatus(StrEnum):
    FDA_APPROVED = "fda_approved"
    COMPOUNDABLE_503A = "compoundable_503a"
    GRAY_ZONE = "gray_zone"
    UNAPPROVED_PROHIBITED = "unapproved_prohibited"


class EvidenceTier(StrEnum):
    HUMAN_RCT = "human_rct"
    HUMAN_OBSERVATIONAL = "human_observational"
    PRECLINICAL_ANIMAL = "preclinical_animal"
    IN_VITRO = "in_vitro"
    ANECDOTAL_ONLY = "anecdotal_only"


class SourceReference(BaseModel):
    title: str
    url: HttpUrl
    source_type: str
    external_id: str | None = None


class ClaimEvidence(BaseModel):
    claim: str
    demonstrated: str
    evidence_tier: EvidenceTier
    source_ids: list[str] = Field(default_factory=list)


class PeptideRecord(BaseModel):
    slug: str
    primary_name: str
    aliases: list[str] = Field(default_factory=list)
    pharmacological_class: str
    regulatory_status: RegulatoryStatus
    regulatory_note: str
    regulatory_last_reviewed: date
    regulatory_source: HttpUrl
    wada_status: str
    evidence_tier: EvidenceTier
    claims_vs_evidence: list[ClaimEvidence] = Field(default_factory=list)
    approved_uses: list[str] = Field(default_factory=list)
    safety_flags: list[str] = Field(default_factory=list)
    sources: list[SourceReference] = Field(default_factory=list)


class SourceDocument(BaseModel):
    id: str
    peptide_slug: str
    source_type: str
    title: str
    text: str
    url: str
    external_id: str | None = None
    metadata: dict = Field(default_factory=dict)


class Chunk(BaseModel):
    id: str
    document_id: str
    peptide_slug: str
    source_type: str
    title: str
    text: str
    url: str
    external_id: str | None = None
    chunk_index: int
    metadata: dict = Field(default_factory=dict)


class Citation(BaseModel):
    number: int
    title: str
    url: str
    source_type: str
    external_id: str | None = None


class AnswerResponse(BaseModel):
    answer: str
    citations: list[Citation]
    regulatory_status: RegulatoryStatus | None = None
    evidence_tier: EvidenceTier | None = None
    disclaimer: str = "Educational information only; not medical advice."


# ---------------------------------------------------------------------------
# Licensed clinician finder
#
# The "in person" half of the product. It routes a curious user to a licensed
# professional who can evaluate them, diagnose, and decide what is appropriate,
# which may or may not involve a peptide. The design keeps that honest in two
# ways that matter:
#   1. Specialty is a closed set of legitimate medical fields (below). There is
#      deliberately no way to search for "doctors who prescribe peptides"; that
#      would just rebuild a sourcing channel wearing a lab coat.
#   2. Results are a directory of licensed providers, never an endorsement.
# ---------------------------------------------------------------------------


class ClinicianSpecialty(StrEnum):
    """The only specialties the finder will search. A closed, legitimate set."""

    ENDOCRINOLOGY = "endocrinology"
    SPORTS_MEDICINE = "sports_medicine"
    PHYSICAL_MEDICINE_REHAB = "physical_medicine_rehab"
    FAMILY_MEDICINE = "family_medicine"
    INTERNAL_MEDICINE = "internal_medicine"


class Provider(BaseModel):
    npi: str
    name: str
    entity_type: str                      # "individual" or "organization"
    credential: str | None = None
    primary_specialty: str | None = None
    specialties: list[str] = Field(default_factory=list)
    address_line: str = ""
    city: str = ""
    state: str = ""
    postal_code: str = ""
    phone: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    distance_miles: float | None = None
    profile_url: str = ""


class ProviderSearchResult(BaseModel):
    specialty: ClinicianSpecialty
    state: str
    city: str | None = None
    count: int = 0
    center_lat: float | None = None
    center_lng: float | None = None
    zip_code: str | None = None
    providers: list[Provider] = Field(default_factory=list)
    disclaimer: str = (
        "This is a directory of licensed clinicians by medical specialty, not an "
        "endorsement or a list of peptide prescribers. A qualified clinician evaluates "
        "you first and decides what is appropriate, which may or may not involve a peptide."
    )
