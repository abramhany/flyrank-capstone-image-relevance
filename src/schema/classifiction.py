from pydantic import BaseModel, Field


class PostClassification(BaseModel):
    subject: str = Field(
        ...,
        min_length=1,
        description="A single broad noun (e.g., 'fox', 'lion', 'cat', 'dog').",
    )
    category: str = Field(
        ...,
        min_length=1,
        description="A single broad noun (e.g., 'animal', 'person', 'vehicle', 'food', 'object', 'landscape').",
    )

