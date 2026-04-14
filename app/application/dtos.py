from dataclasses import dataclass
from datetime import datetime
from typing import Self

from app.core.utlls import SafeModelMapper
from app.infrastructure.db.models import AskInteractionModel, AskInteractionSourceModel


@dataclass
class RetrievedChunkData:
    document_id: str
    chunk_id: str
    snippet: str
    score: float


@dataclass
class AskCommand:
    question: str


@dataclass
class SourceItemData:
    document_id: str
    chunk_id: str
    snippet: str

    @classmethod
    def from_model(cls, model: AskInteractionSourceModel) -> Self:
        return cls(
            document_id=model.document_id,
            chunk_id=model.chunk_id,
            snippet=model.snippet,
        )


@dataclass
class AskData(SafeModelMapper):
    answer: str
    sources: list[SourceItemData]
    confidence: float
    decision: str
    decision_reason: str
    id: int | None = None

    @classmethod
    def from_model(cls, model: AskInteractionModel) -> Self:
        return cls(
            id=model.id,
            answer=model.answer,
            sources=[SourceItemData.from_model(obj) for obj in model.sources],
            confidence=model.confidence,
            decision_reason=model.decision_reason,
            decision=model.decision,
        )


@dataclass
class AskInteractionSourceData(SafeModelMapper):
    document_id: str
    chunk_id: str
    snippet: str

    @classmethod
    def from_model(cls, model: AskInteractionSourceModel) -> Self:
        return cls(
            document_id=model.document_id,
            chunk_id=model.chunk_id,
            snippet=model.snippet,
        )


@dataclass
class AskInteractionDetailData(SafeModelMapper):
    id: int
    question: str
    answer: str
    confidence: float
    decision: str
    created_at: datetime
    sources: list[AskInteractionSourceData]
    decision_reason: str

    @classmethod
    def from_model(cls, model: AskInteractionModel) -> Self:
        return cls(
            id=model.id,
            question=model.question,
            answer=model.answer,
            confidence=model.confidence,
            decision=model.decision,
            created_at=model.created_at,
            sources=AskInteractionSourceData.from_models(model.sources),
            decision_reason=model.decision_reason,
        )
