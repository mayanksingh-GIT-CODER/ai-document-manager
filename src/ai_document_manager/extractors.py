from __future__ import annotations

from io import BytesIO
from pathlib import Path


class ExtractionError(ValueError):
    """Raised when a supported document cannot be read."""


def extract_text(filename: str, payload: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if not payload:
        raise ExtractionError("The uploaded document is empty")
    if suffix in {".txt", ".md", ".csv"}:
        return payload.decode("utf-8", errors="replace").strip()
    if suffix == ".pdf":
        from pypdf import PdfReader

        try:
            reader = PdfReader(BytesIO(payload))
            return "\n\n".join((page.extract_text() or "").strip() for page in reader.pages).strip()
        except Exception as exc:
            raise ExtractionError("The PDF could not be parsed") from exc
    if suffix in {".png", ".jpg", ".jpeg"}:
        try:
            import pytesseract
            from PIL import Image

            return pytesseract.image_to_string(Image.open(BytesIO(payload))).strip()
        except Exception as exc:
            raise ExtractionError("OCR requires a working Tesseract installation") from exc
    raise ExtractionError(f"Unsupported document type: {suffix or 'unknown'}")
