from pydantic import BaseModel, Field, field_validator


class ScoreRequest(BaseModel):
    amount: float = Field(
        ...,
        gt=0,
        description="Transaction amount in major currency units (e.g. EUR)",
    )
    country: str = Field(
        ...,
        min_length=2,
        max_length=2,
        description="ISO 3166-1 alpha-2 country code",
    )
    merchant: str = Field(
        ...,
        min_length=1,
        description="Merchant category or identifier",
    )

    @field_validator("country")
    def country_upper(cls, v: str) -> str:
        return v.upper()

    @field_validator("merchant")
    def merchant_trim(cls, v: str) -> str:
        return v.strip()


class ScoreResponse(BaseModel):
    risk_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Risk score between 0.0 (low) and 1.0 (high)",
    )
