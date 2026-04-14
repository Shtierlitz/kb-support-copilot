from typing import Protocol

from app.application.dtos import AskData, RetrievedChunkData


class AnswerGenerator(Protocol):
    def generate(self, question: str, chunks: list[RetrievedChunkData]) -> AskData: ...


class KnowledgeRetriever(Protocol):
    def retrieve(self, question: str) -> list[RetrievedChunkData]: ...
