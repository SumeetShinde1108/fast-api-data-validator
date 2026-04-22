from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ValidationErrorItem(BaseModel):
    path: str = Field(..., description="JSON path where the validation error happened.")
    message: str = Field(..., description="Human-readable validation error message.")
    validator: str = Field(..., description="The JSON Schema validator rule that failed.")


class ValidationSuccessResponse(BaseModel):
    status: str = "accepted"
    message: str
    schema_document: str
    record_id: int
    payload: dict[str, Any]


class StoredDocumentResponse(BaseModel):
    record_id: int
    schema_document: str
    payload: dict[str, Any]
    created_at: str


class ValidationFailureResponse(BaseModel):
    status: str = "rejected"
    message: str
    schema_document: str
    errors: list[ValidationErrorItem]
