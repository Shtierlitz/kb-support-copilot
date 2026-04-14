import re
from pathlib import Path

from app.application.dtos import RetrievedChunkData
from app.application.protocols import KnowledgeRetriever


class FileKnowledgeRetriever(KnowledgeRetriever):
    def __init__(self, base_path: Path, top_k: int = 3) -> None:
        self.base_path = base_path
        self.top_k = top_k

    def retrieve(self, question: str) -> list[RetrievedChunkData]:
        question_terms = self._tokenize(question)
        chunks: list[RetrievedChunkData] = []

        for file_path in sorted(self.base_path.glob('*.md')):
            content = file_path.read_text(encoding='utf-8').strip()

            if not content:
                continue

            for chunk_id, snippet in self._split_into_chunks(file_path.stem, content):
                chunk_terms = self._tokenize(snippet)
                overlap = question_terms & chunk_terms

                if not overlap:
                    continue

                score = len(overlap) / len(question_terms) if question_terms else 0.0

                chunks.append(
                    RetrievedChunkData(
                        document_id=file_path.stem,
                        chunk_id=chunk_id,
                        snippet=snippet,
                        score=score,
                    )
                )

        sorted_chunks = sorted(chunks, key=lambda chunk: chunk.score, reverse=True)
        return sorted_chunks[: self.top_k]

    @staticmethod
    def _split_into_chunks(document_id: str, content: str) -> list[tuple[str, str]]:
        parts = re.split(r'(?m)^## ', content)

        if len(parts) == 1:
            return [(f'{document_id}-full', content)]

        title_block = parts[0].strip()
        chunks: list[tuple[str, str]] = []

        for index, section in enumerate(parts[1:], start=1):
            section = section.strip()
            if not section:
                continue

            snippet = f'{title_block}\n\n## {section}'.strip()
            chunks.append((f'{document_id}-section-{index}', snippet))

        return chunks

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        stop_words = {
            'a',
            'an',
            'and',
            'are',
            'can',
            'does',
            'for',
            'get',
            'how',
            'i',
            'if',
            'in',
            'is',
            'it',
            'of',
            'on',
            'or',
            'the',
            'to',
            'what',
            'when',
            'with',
        }

        tokens = set(re.findall(r'[a-z0-9]+', text.lower()))
        return {token for token in tokens if len(token) >= 3 and token not in stop_words}
