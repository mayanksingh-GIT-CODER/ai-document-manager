import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from ai_document_manager.api import app  # noqa: E402

__all__ = ["app"]
