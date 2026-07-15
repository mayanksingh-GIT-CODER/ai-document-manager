# API

- `POST /documents` — multipart upload with optional title and comma-separated tags
- `GET /documents` — list latest document versions
- `GET /documents/{id}/versions` — immutable version history
- `GET /search?q=` — latest-version text, title, and tag search
- `POST /chat` — ask across the library or one document and receive citations

