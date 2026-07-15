import pytest

from ai_document_manager.extractors import ExtractionError, extract_text


def test_text_extraction() -> None:
    assert extract_text("note.txt", b"Hello document world") == "Hello document world"


def test_empty_document_is_rejected() -> None:
    with pytest.raises(ExtractionError, match="empty"):
        extract_text("note.txt", b"")


def test_unknown_type_is_rejected() -> None:
    with pytest.raises(ExtractionError, match="Unsupported"):
        extract_text("archive.exe", b"some payload")
