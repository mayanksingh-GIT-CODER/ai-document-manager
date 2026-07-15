from __future__ import annotations

import re

from .extractors import extract_text
from .retrieval import answer_question
from .store import DocumentStore


class DocumentService:
    def __init__(self, store: DocumentStore) -> None:
        self.store = store

    def upload(
        self, filename: str, payload: bytes, title: str | None = None, tags: list[str] | None = None
    ) -> dict:
        content = extract_text(filename, payload)
        if len(content) < 10:
            raise ValueError("The document does not contain enough extractable text")
        normalized_tags = self._tags(tags or [])
        resolved_title = (title or filename.rsplit(".", 1)[0]).strip()
        return self.store.create_document(resolved_title, filename, content, normalized_tags)

    def add_version(self, document_id: int, filename: str, payload: bytes) -> dict:
        content = extract_text(filename, payload)
        if len(content) < 10:
            raise ValueError("The new version does not contain enough text")
        return self.store.add_version(document_id, content)

    def chat(self, question: str, document_id: int | None = None) -> dict:
        if len(question.strip()) < 3:
            raise ValueError("Question must contain at least 3 characters")
        documents = [self.store.get_document(document_id)] if document_id else self.store.list_documents()
        return answer_question(question, documents)

    @staticmethod
    def _tags(tags: list[str]) -> list[str]:
        return sorted({re.sub(r"[^a-z0-9-]", "", tag.strip().lower()) for tag in tags if tag.strip()})[:10]
