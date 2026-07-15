from __future__ import annotations

import os
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from .extractors import ExtractionError
from .service import DocumentService
from .store import DocumentStore

app = FastAPI(title="AI Document Manager", version="1.0.0")
store = DocumentStore(os.getenv("DATABASE_PATH", "data/documents.db"))
service = DocumentService(store)


class ChatRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    document_id: int | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/documents")
def documents() -> list[dict]:
    return store.list_documents()


@app.post("/documents", status_code=201)
async def upload_document(
    file: Annotated[UploadFile, File()],
    title: Annotated[str, Form()] = "",
    tags: Annotated[str, Form()] = "",
) -> dict:
    try:
        return service.upload(
            file.filename or "document.txt", await file.read(), title or None, tags.split(",")
        )
    except (ValueError, ExtractionError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/documents/{document_id}/versions")
def versions(document_id: int) -> list[dict]:
    return store.versions(document_id)


@app.get("/search")
def search(q: str = "") -> list[dict]:
    return store.search(q)


@app.post("/chat")
def chat(request: ChatRequest) -> dict:
    return service.chat(request.question, request.document_id)
