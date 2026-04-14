from app.application.dtos import AskCommand, AskData, AskInteractionDetailData
from app.application.protocols import AnswerGenerator, KnowledgeRetriever
from app.infrastructure.db.repositories.ask_interaction_repository import AskInteractionRepository


class AskService:
    def __init__(
        self,
        interaction_repository: AskInteractionRepository,
        knowledge_retriever: KnowledgeRetriever,
        answer_generator: AnswerGenerator,
    ) -> None:
        self.interaction_repository = interaction_repository
        self.knowledge_retriever = knowledge_retriever
        self.answer_generator = answer_generator

    def build_answer(self, command: AskCommand) -> int:
        retrieved_chunks = self.knowledge_retriever.retrieve(command.question)
        result = self.answer_generator.generate(command.question, retrieved_chunks)
        return self.interaction_repository.create_interaction(command.question, result)

    def get_interaction(self, interaction_id: int) -> AskInteractionDetailData:
        return self.interaction_repository.get_detailed_interaction(interaction_id)

    def get_all_interactions(self) -> list[AskInteractionDetailData]:
        return self.interaction_repository.get_all_interactions()

    def get_ask_data(self, obj_id: int) -> AskData:
        return self.interaction_repository.get_ask_data(obj_id)
