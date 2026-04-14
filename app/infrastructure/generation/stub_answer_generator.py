from app.application.dtos import AskData, RetrievedChunkData, SourceItemData
from app.application.protocols import AnswerGenerator


class StubAnswerGenerator(AnswerGenerator):
    def generate(self, question: str, chunks: list[RetrievedChunkData]) -> AskData:
        if not chunks:
            return AskData(
                answer='I could not find enough relevant information in the knowledge base.',
                sources=[],
                confidence=0.2,
                decision='needs_escalation',
                decision_reason='No relevant knowledge base evidence was found.',
            )
        top_chunk = chunks[0]
        grounded_answer = self._build_grounded_answer(top_chunk.snippet)
        is_escalation = self._looks_like_escalation_case(top_chunk.snippet)

        return AskData(
            answer=grounded_answer,
            sources=[
                SourceItemData(
                    document_id=chunk.document_id,
                    chunk_id=chunk.chunk_id,
                    snippet=chunk.snippet,
                )
                for chunk in chunks
            ],
            confidence=min(0.95, max(0.4, top_chunk.score)),
            decision='needs_escalation' if is_escalation else 'answered',
            decision_reason=(
                'Top retrieved chunk contains escalation-oriented guidance.'
                if is_escalation
                else 'Answer was based on the highest-scoring retrieved knowledge chunk.'
            ),
        )

    @staticmethod
    def _build_grounded_answer(snippet: str) -> str:
        lines = [line.strip() for line in snippet.splitlines() if line.strip()]
        content_lines = [line for line in lines if not line.startswith('#')]

        if not content_lines:
            return 'I found a relevant document section, but it does not contain enough plain-text guidance yet.'

        summary = ' '.join(content_lines[:2]).strip()
        return summary

    @staticmethod
    def _looks_like_escalation_case(snippet: str) -> bool:
        normalized = snippet.lower()
        return 'escalate' in normalized or 'must not' in normalized
