from pydantic import BaseModel, Field

from app.models.domain import ClinicianSpecialty


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    peptide_slug: str = "bpc-157"


class ProviderSearchRequest(BaseModel):
    specialty: ClinicianSpecialty
    state: str = Field(min_length=2, max_length=2, description="Two-letter US state code, e.g. FL")
    city: str | None = Field(default=None, max_length=80)
    postal_code: str | None = Field(default=None, max_length=10)
    limit: int = Field(default=20, ge=1, le=200)
