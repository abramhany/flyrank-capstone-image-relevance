from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

CategoryType = Literal[
    "animal",
    "person",
    "object",
    "vehicle",
    "food",
    "landscape",
    "building",
    "plant",
    "other",
]


class ImageClassification(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    subject: str = Field(
        min_length=1,
        max_length=50,
        description="1-3 word name of the single primary subject",
    )
    category: CategoryType = Field(
        description="Single broad category",
    )
    attributes: list[str] = Field(
        min_length=1,
        max_length=6,
        description="3 to 5 short visual feature tags",
    )
    caption: str = Field(
        min_length=5,
        max_length=150,
        description="One concise sentence under 15 words",
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="Decimal confidence score between 0.0 and 1.0",
    )

    @field_validator("subject")
    @classmethod
    def no_comma_list_in_subject(cls, v: str) -> str:
        if "," in v:
            raise ValueError("subject must be a single phrase, not a comma-separated list")
        return v

    @field_validator("attributes")
    @classmethod
    def clean_attributes(cls, v: list[str]) -> list[str]:
        cleaned = [item.strip() for item in v if item.strip()]
        if not cleaned:
            raise ValueError("attributes cannot contain only empty strings")
        return cleaned

    @field_validator("confidence", mode="before")
    @classmethod
    def normalize_percentage(cls, v: float) -> float:
        # Optional: auto-convert 0-100 scores (like 94 or 100) to 0.0-1.0
        # Remove this validator if you prefer to strictly reject values > 1.0
        if isinstance(v, (int, float)) and 1.0 < v <= 100.0:
            return round(v / 100.0, 4)
        return v