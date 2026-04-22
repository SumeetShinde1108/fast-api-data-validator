from __future__ import annotations

import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SCHEMA_PATH = BASE_DIR / "docs" / "request_schema.json"
DEFAULT_DATABASE_PATH = BASE_DIR / "data" / "app.db"


def get_schema_document_path() -> Path:
    configured_path = os.getenv("SCHEMA_DOCUMENT_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return DEFAULT_SCHEMA_PATH


def get_database_path() -> Path:
    configured_path = os.getenv("DATABASE_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return DEFAULT_DATABASE_PATH
