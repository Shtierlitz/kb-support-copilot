from dataclasses import asdict
from datetime import datetime
from typing import Self

from pydantic import BaseModel

from app.application.dtos import AskInteractionDetailData


class AskInteractionSourceResponse(BaseModel):
    document_id: str
    chunk_id: str
    snippet: str


class AskInteractionDetailResponse(BaseModel):
    id: int
    question: str
    answer: str
    confidence: float
    decision: str
    created_at: datetime
    sources: list[AskInteractionSourceResponse]
    decision_reason: str

    @classmethod
    def from_result(cls, result: AskInteractionDetailData) -> Self:
        return cls.model_validate(asdict(result))
