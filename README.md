# AI Document Manager

[![CI](https://github.com/mayanksingh-GIT-CODER/ai-document-manager/actions/workflows/ci.yml/badge.svg)](https://github.com/mayanksingh-GIT-CODER/ai-document-manager/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)

A versioned document workspace with in-memory extraction, optional OCR, tags, search, and grounded Q&A that always returns supporting document and version citations.

![AI Document Manager dashboard](assets/dashboard.png)

## Features

- Upload TXT, Markdown, CSV, PDF, PNG, and JPEG documents
- PDF text extraction and optional Tesseract OCR for images
- Original binaries processed in memory and not persisted
- Immutable document versions with latest-version search
- Normalized tags and library search
- Extractive grounded chat with title, version, and excerpt citations
- FastAPI upload/search/chat endpoints and Streamlit dashboard
- Tests, Docker, architecture docs, and CI

## Architecture

![Architecture](assets/architecture.svg)

See [docs/architecture.md](docs/architecture.md) and [docs/api.md](docs/api.md).

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

API: `uvicorn api:app --reload`, then open `http://127.0.0.1:8000/docs`.

Image OCR additionally requires the Tesseract executable installed on the host. The application returns a clear extraction error when OCR is unavailable.

## Quality checks

```bash
pip install -r requirements-dev.txt
ruff check .
python -m pytest
```

## Grounding guarantee

The chat layer is extractive: it only returns passages found in indexed documents. When no passage overlaps the question, it explicitly says evidence was not found. This avoids presenting unsupported generated claims.

## Roadmap

- PostgreSQL full-text search and vector hybrid retrieval
- Verified background OCR jobs
- Workspace authentication and sharing roles
- Signed object-storage uploads for large files

## License

MIT © Mayank Singh. See [LICENSE](LICENSE).
