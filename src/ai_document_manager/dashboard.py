from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from .service import DocumentService
from .store import DocumentStore

DEMO = """AI Document Manager Architecture

The system stores immutable document versions and exposes only the latest version in search results.
Grounded chat ranks passages by query-term overlap and returns document title and version citations.
OCR is available for PNG and JPEG files when Tesseract is installed on the host.
Uploaded files are processed in memory and the original binary is not persisted.
"""


@st.cache_resource
def get_service() -> DocumentService:
    path = Path(tempfile.gettempdir()) / "ai-document-manager-demo.db"
    return DocumentService(DocumentStore(path))


def ensure_demo(service: DocumentService) -> dict:
    documents = service.store.list_documents()
    if documents:
        return documents[0]
    return service.upload("architecture.md", DEMO.encode(), "Architecture Guide", ["architecture", "rag"])


def main() -> None:
    st.set_page_config(page_title="AI Document Manager", page_icon="🗂️", layout="wide")
    st.title("AI Document Manager")
    st.caption("Upload, version, search, and chat with documents—with citations.")
    service = get_service()
    demo = ensure_demo(service)

    with st.sidebar:
        st.subheader("Library")
        upload = st.file_uploader("Add document", type=["txt", "md", "csv", "pdf", "png", "jpg", "jpeg"])
        tags = st.text_input("Tags", "project, notes")
        if upload and st.button("Index document", use_container_width=True):
            try:
                service.upload(upload.name, upload.getvalue(), tags=tags.split(","))
                st.success("Document indexed")
            except ValueError as exc:
                st.error(str(exc))

    metrics = st.columns(3)
    documents = service.store.list_documents()
    metrics[0].metric("Documents", len(documents))
    metrics[1].metric("Versions", sum(len(service.store.versions(item["id"])) for item in documents))
    metrics[2].metric("OCR", "Ready when installed")

    search_tab, chat_tab, version_tab = st.tabs(["Search", "Grounded chat", "Version history"])
    with search_tab:
        query = st.text_input("Search library", "citations")
        results = service.store.search(query)
        for item in results:
            with st.container(border=True):
                st.markdown(f"**{item['title']}** · v{item['version_no']}")
                st.write(" ".join(item["content"].split()[:35]) + "…")
                st.markdown(" ".join(f"`#{tag}`" for tag in item["tags"]))
    with chat_tab:
        question = st.text_input("Ask a question", "How does grounded chat provide evidence?")
        if st.button("Answer with citations", type="primary", use_container_width=True):
            st.session_state["document_answer"] = service.chat(question)
    with version_tab:
        versions = service.store.versions(demo["id"])
        st.dataframe(
            [
                {
                    "version": item["version_no"],
                    "created_at": item["created_at"],
                    "characters": len(item["content"]),
                }
                for item in versions
            ],
            use_container_width=True,
            hide_index=True,
        )

    answer = st.session_state.get("document_answer")
    if answer:
        st.subheader("Grounded answer")
        st.write(answer["answer"])
        st.subheader("Sources")
        for citation in answer["citations"]:
            st.caption(f"{citation['title']} · version {citation['version']}")
            st.markdown(f"> {citation['excerpt']}")
