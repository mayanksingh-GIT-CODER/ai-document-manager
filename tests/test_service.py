import pytest

from ai_document_manager.service import DocumentService
from ai_document_manager.store import DocumentStore


@pytest.fixture
def service(tmp_path) -> DocumentService:
    return DocumentService(DocumentStore(tmp_path / "documents.db"))


def test_upload_search_tags_and_versions(service: DocumentService) -> None:
    document = service.upload(
        "guide.md",
        b"Grounded answers include a title and version citation for every retrieved passage.",
        tags=["RAG", "Project Notes"],
    )
    assert document["tags"] == ["projectnotes", "rag"]
    assert service.store.search("citation")[0]["id"] == document["id"]
    updated = service.add_version(
        document["id"],
        "guide.md",
        b"Version two keeps grounded answers and adds source excerpts to citations.",
    )
    assert updated["version_no"] == 2
    assert len(service.store.versions(document["id"])) == 2


def test_chat_returns_citations(service: DocumentService) -> None:
    document = service.upload(
        "security.txt", b"Uploaded binaries are processed in memory. Original files are not persisted."
    )
    answer = service.chat("Are original files persisted?", document["id"])
    assert answer["citations"][0]["document_id"] == document["id"]
    assert "not persisted" in answer["answer"]


def test_chat_refuses_unsupported_claim(service: DocumentService) -> None:
    service.upload("guide.txt", b"The service supports document search and grounded answers.")
    answer = service.chat("What is the quarterly revenue?")
    assert answer["citations"] == []
    assert "could not find" in answer["answer"]


def test_short_content_is_rejected(service: DocumentService) -> None:
    with pytest.raises(ValueError, match="enough"):
        service.upload("tiny.txt", b"short")
