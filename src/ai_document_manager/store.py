from __future__ import annotations

import json
import sqlite3
from pathlib import Path


class DocumentStore:
    def __init__(self, path: str | Path = "data/documents.db") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript(
                """
                PRAGMA foreign_keys = ON;
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY, title TEXT NOT NULL, filename TEXT NOT NULL,
                    tags TEXT NOT NULL DEFAULT '[]', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS versions (
                    id INTEGER PRIMARY KEY, document_id INTEGER NOT NULL, version_no INTEGER NOT NULL,
                    content TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE,
                    UNIQUE(document_id, version_no)
                );
                """
            )

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create_document(self, title: str, filename: str, content: str, tags: list[str]) -> dict:
        with self.connect() as db:
            cursor = db.execute(
                "INSERT INTO documents(title, filename, tags) VALUES (?, ?, ?)",
                (title, filename, json.dumps(tags)),
            )
            document_id = cursor.lastrowid
            db.execute(
                "INSERT INTO versions(document_id, version_no, content) VALUES (?, 1, ?)",
                (document_id, content),
            )
        return self.get_document(document_id)

    def add_version(self, document_id: int, content: str) -> dict:
        with self.connect() as db:
            row = db.execute(
                "SELECT COALESCE(MAX(version_no), 0) + 1 AS next_no FROM versions WHERE document_id = ?",
                (document_id,),
            ).fetchone()
            db.execute(
                "INSERT INTO versions(document_id, version_no, content) VALUES (?, ?, ?)",
                (document_id, row["next_no"], content),
            )
        return self.get_document(document_id)

    def set_tags(self, document_id: int, tags: list[str]) -> dict:
        with self.connect() as db:
            cursor = db.execute("UPDATE documents SET tags = ? WHERE id = ?", (json.dumps(tags), document_id))
            if cursor.rowcount == 0:
                raise LookupError("Document not found")
        return self.get_document(document_id)

    def get_document(self, document_id: int) -> dict:
        with self.connect() as db:
            row = db.execute(
                """SELECT d.*, v.version_no, v.content, v.created_at AS version_created_at
                   FROM documents d JOIN versions v ON v.document_id = d.id
                   WHERE d.id = ? ORDER BY v.version_no DESC LIMIT 1""",
                (document_id,),
            ).fetchone()
        if not row:
            raise LookupError("Document not found")
        return self._document(row)

    def list_documents(self) -> list[dict]:
        with self.connect() as db:
            rows = db.execute(
                """SELECT d.*, v.version_no, v.content, v.created_at AS version_created_at
                   FROM documents d JOIN versions v ON v.document_id = d.id
                   WHERE v.version_no = (
                       SELECT MAX(v2.version_no) FROM versions v2 WHERE v2.document_id = d.id
                   )
                   ORDER BY d.id DESC"""
            ).fetchall()
        return [self._document(row) for row in rows]

    def versions(self, document_id: int) -> list[dict]:
        with self.connect() as db:
            rows = db.execute(
                "SELECT version_no, content, created_at FROM versions "
                "WHERE document_id = ? ORDER BY version_no DESC",
                (document_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def search(self, query: str) -> list[dict]:
        return (
            [
                item
                for item in self.list_documents()
                if query.lower() in item["content"].lower()
                or query.lower() in item["title"].lower()
                or any(query.lower() in tag for tag in item["tags"])
            ]
            if query.strip()
            else self.list_documents()
        )

    @staticmethod
    def _document(row: sqlite3.Row) -> dict:
        item = dict(row)
        item["tags"] = json.loads(item["tags"])
        return item
