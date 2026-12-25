from typing import Literal
from pydantic import BaseModel, Field


class NamedEntity(BaseModel):
    text: str = Field(min_length=1)
    type: Literal["PER", "LOC", "ORG"]


class TextAnalysisResult(BaseModel):
    comment_id: str = Field(min_length=1)
    sentiment: Literal["positive", "negative", "neutral"]
    sentiment_score: float = Field(ge=0, le=1)
    entities: list[NamedEntity]