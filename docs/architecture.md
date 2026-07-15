# Architecture

Uploads are read into memory and routed by extension. Text formats decode locally, PDFs use `pypdf`, and images use optional Tesseract OCR. Only extracted text and metadata are stored.

`DocumentStore` keeps document identity separate from immutable versions. Search and chat read only the newest version. Grounded chat splits content into passages, scores query-term overlap, and returns the best passages with document ID, title, and version.

## Trust boundaries

- Original binaries are never written to disk by the application.
- SQL uses parameters and tags are normalized.
- OCR failures do not silently return blank documents.
- Chat refuses to answer when no supporting passage exists.

