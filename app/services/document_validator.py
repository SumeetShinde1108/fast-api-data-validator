from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError, ValidationError

from app.config import get_schema_document_path


class DocumentValidationConfigurationError(RuntimeError):
    """Raised when the schema document cannot be loaded or compiled."""


@dataclass(frozen=True)
class ValidationIssue:
    path: str
    message: str
    validator: str


@dataclass(frozen=True)
class DocumentValidationResult:
    is_valid: bool
    errors: list[ValidationIssue]


class DocumentValidator:
    def __init__(self, schema_path: Path) -> None:
        self.schema_path = schema_path
        self.schema = self._load_schema(schema_path)
        self.validator = Draft202012Validator(
            schema=self.schema,
            format_checker=FormatChecker(),
        )

    def _load_schema(self, schema_path: Path) -> dict[str, Any]:
        if not schema_path.exists():
            raise DocumentValidationConfigurationError(
                f"Schema document not found: {schema_path}"
            )

        try:
            with schema_path.open("r", encoding="utf-8") as schema_file:
                schema = json.load(schema_file)
        except json.JSONDecodeError as exc:
            raise DocumentValidationConfigurationError(
                f"Schema document is not valid JSON: {schema_path}"
            ) from exc

        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError as exc:
            raise DocumentValidationConfigurationError(
                f"Schema document is not a valid JSON Schema: {schema_path}"
            ) from exc

        return schema

    def validate(self, payload: dict[str, Any]) -> DocumentValidationResult:
        errors = sorted(self.validator.iter_errors(payload), key=self._sort_key)
        issues = [self._to_issue(error) for error in errors]
        return DocumentValidationResult(is_valid=not issues, errors=issues)

    @staticmethod
    def _sort_key(error: ValidationError) -> tuple[Any, ...]:
        return tuple(str(part) for part in error.absolute_path)

    @staticmethod
    def _to_issue(error: ValidationError) -> ValidationIssue:
        json_path = "$"
        if error.absolute_path:
            for part in error.absolute_path:
                if isinstance(part, int):
                    json_path += f"[{part}]"
                else:
                    json_path += f".{part}"
        return ValidationIssue(
            path=json_path,
            message=error.message,
            validator=error.validator,
        )


@lru_cache(maxsize=1)
def get_document_validator() -> DocumentValidator:
    return DocumentValidator(schema_path=get_schema_document_path())
