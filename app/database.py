from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.config import get_database_path


@dataclass(frozen=True)
class StoredDocument:
    record_id: int
    payload: dict[str, Any]
    created_at: str


class Database:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def initialize(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.database_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.commit()

    def save_document(self, payload: dict[str, Any]) -> StoredDocument:
        serialized_payload = json.dumps(payload, separators=(",", ":"), ensure_ascii=True)
        with sqlite3.connect(self.database_path) as connection:
            cursor = connection.execute(
                """
                INSERT INTO documents (payload_json)
                VALUES (?)
                """,
                (serialized_payload,),
            )
            record_id = cursor.lastrowid
            connection.commit()
            row = connection.execute(
                """
                SELECT id, payload_json, created_at
                FROM documents
                WHERE id = ?
                """,
                (record_id,),
            ).fetchone()

        return StoredDocument(
            record_id=row[0],
            payload=json.loads(row[1]),
            created_at=row[2],
        )

    def get_document(self, record_id: int) -> StoredDocument | None:
        with sqlite3.connect(self.database_path) as connection:
            row = connection.execute(
                """
                SELECT id, payload_json, created_at
                FROM documents
                WHERE id = ?
                """,
                (record_id,),
            ).fetchone()

        if row is None:
            return None

        return StoredDocument(
            record_id=row[0],
            payload=json.loads(row[1]),
            created_at=row[2],
        )


database = Database(get_database_path())
