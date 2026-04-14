from dataclasses import asdict
from typing import Self

from pydantic import BaseModel, Field

from app.application.dtos import AskData


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


class SourceItem(BaseModel):
    document_id: str
    chunk_id: str
    snippet: str


class AskResponse(BaseModel):
    id: int
    answer: str
    sources: list[SourceItem]
    confidence: float
    decision: str
    decision_reason: str

    @classmethod
    def from_result(cls, result: AskData) -> Self:
        return cls.model_validate(asdict(result))
