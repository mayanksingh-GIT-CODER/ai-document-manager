import importlib

from fastapi.testclient import TestClient


def make_client(tmp_path, monkeypatch) -> TestClient:
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "api.db"))
    import ai_document_manager.api as api_module

    return TestClient(importlib.reload(api_module).app)


def test_upload_search_and_chat_api(tmp_path, monkeypatch) -> None:
    client = make_client(tmp_path, monkeypatch)
    upload = client.post(
        "/documents",
        files={"file": ("guide.txt", b"Grounded chat returns evidence and version citations.", "text/plain")},
        data={"title": "Guide", "tags": "rag, docs"},
    )
    assert upload.status_code == 201
    document_id = upload.json()["id"]
    assert client.get("/search", params={"q": "evidence"}).json()[0]["id"] == document_id
    answer = client.post("/chat", json={"question": "How does chat return evidence?"})
    assert answer.status_code == 200
    assert answer.json()["citations"]


def test_health(tmp_path, monkeypatch) -> None:
    client = make_client(tmp_path, monkeypatch)
    assert client.get("/health").json() == {"status": "ok"}
