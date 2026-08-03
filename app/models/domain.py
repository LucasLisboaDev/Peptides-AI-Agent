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
