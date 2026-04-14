from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.application.dtos import AskData, AskInteractionDetailData
from app.infrastructure.db.models.ask_interaction import (
    AskInteractionModel,
    AskInteractionSourceModel,
)
from app.infrastructure.db.repositories.base import BaseRepository


class AskInteractionRepository(BaseRepository[AskInteractionModel, AskInteractionDetailData]):
    model = AskInteractionModel
    dataclass = AskInteractionDetailData

    def create_interaction(self, question: str, result: AskData) -> int:
        interaction = AskInteractionModel(
            question=question,
            answer=result.answer,
            confidence=result.confidence,
            decision=result.decision,
            decision_reason=result.decision_reason,
            sources=[
                AskInteractionSourceModel(
                    document_id=source.document_id,
                    chunk_id=source.chunk_id,
                    snippet=source.snippet,
                )
                for source in result.sources
            ],
        )
        self.session.add(interaction)
        self.session.commit()
        self.session.refresh(interaction)
        return interaction.id

    def get_detailed_interaction(self, obj_id: int) -> AskInteractionDetailData:
        statement = select(self.model).options(selectinload(self.model.sources)).where(self.model.id == obj_id)
        obj = self.session.execute(statement).scalar_one_or_none()
        if obj is None:
            raise self.not_found_exception()
        return self.dataclass.from_model(obj)

    def get_all_interactions(self) -> list[AskInteractionDetailData]:
        statement = select(self.model).options(selectinload(self.model.sources))
        objects = self.session.execute(statement).scalars().all()
        return [self.dataclass.from_model(obj) for obj in objects]

    def get_ask_data(self, obj_id: int) -> AskData:
        statement = select(self.model).options(selectinload(self.model.sources)).where(self.model.id == obj_id)
        obj = self.session.execute(statement).scalar_one_or_none()
        if obj is None:
            raise self.not_found_exception()

        return AskData.from_model(obj)
