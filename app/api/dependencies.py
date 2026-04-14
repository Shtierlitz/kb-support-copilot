from pathlib import Path
from typing import Generator

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.protocols import AnswerGenerator, KnowledgeRetriever
from app.application.services.ask_service import AskService
from app.core.config import Settings, get_settings
from app.infrastructure.db.repositories.ask_interaction_repository import AskInteractionRepository
from app.infrastructure.db.session import get_db_session
from app.infrastructure.generation.stub_answer_generator import StubAnswerGenerator
from app.infrastructure.retrieval.file_knowledge_retriever import FileKnowledgeRetriever


def get_knowledge_retriever() -> KnowledgeRetriever:
    return FileKnowledgeRetriever(Path('data/knowledge_base'))


def get_answer_generator() -> AnswerGenerator:
    return StubAnswerGenerator()


def get_session() -> Generator[Session, None, None]:
    yield from get_db_session()


def get_ask_interaction_repository(
    session: Session = Depends(get_session),
) -> AskInteractionRepository:
    return AskInteractionRepository(session)


def get_ask_service(
    interaction_repository: AskInteractionRepository = Depends(get_ask_interaction_repository),
    knowledge_retriever: KnowledgeRetriever = Depends(get_knowledge_retriever),
    answer_generator: AnswerGenerator = Depends(get_answer_generator),
) -> AskService:
    return AskService(interaction_repository, knowledge_retriever, answer_generator)


def get_app_settings() -> Settings:
    return get_settings()
