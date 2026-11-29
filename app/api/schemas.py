from pydantic import BaseModel, Field, model_validator

from app.models.domain import ClinicianSpecialty


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    peptide_slug: str = "bpc-157"


class ProviderSearchRequest(BaseModel):
    specialty: ClinicianSpecialty
    zip_code: str | None = Field(default=None, max_length=10, description="US ZIP; drives closest-first results")
    state: str | None = Field(default=None, min_length=2, max_length=2, description="Two-letter US state code")
    city: str | None = Field(default=None, max_length=80)
    limit: int = Field(default=5, ge=1, le=50)

    @model_validator(mode="after")
    def _need_location(self):
        if not self.zip_code and not self.state:
            raise ValueError("Provide a ZIP code or a state.")
        return self
