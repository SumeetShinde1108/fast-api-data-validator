from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from app.database import database
from app.config import get_schema_document_path
from app.models import (
    StoredDocumentResponse,
    ValidationErrorItem,
    ValidationFailureResponse,
    ValidationSuccessResponse,
)
from app.services.document_validator import (
    DocumentValidationConfigurationError,
    get_document_validator,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    get_document_validator()
    database.initialize()
    yield


app = FastAPI(
    title="Document Storage API",
    description="Validate incoming JSON payloads against a schema document and save valid payloads to SQLite.",
        version="1.0.0",
        lifespan=lifespan,
)


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/documents",
    status_code=201,
    response_model=ValidationSuccessResponse,
    responses={422: {"model": ValidationFailureResponse}},
)
def create_document(
    payload: dict[str, Any],
) -> ValidationSuccessResponse | JSONResponse:
    validator = get_document_validator()
    result = validator.validate(payload)

    if not result.is_valid:
        error_items = [
            ValidationErrorItem(
                path=issue.path,
                message=issue.message,
                validator=issue.validator,
            )
            for issue in result.errors
        ]
        return JSONResponse(
            status_code=422,
            content=ValidationFailureResponse(
                message="Payload failed validation against the schema document.",
                schema_document=str(get_schema_document_path()),
                errors=error_items,
            ).model_dump(),
        )

    stored_document = database.save_document(payload)
    return ValidationSuccessResponse(
        message="Payload matches the schema document and was saved.",
        schema_document=str(get_schema_document_path()),
        record_id=stored_document.record_id,
        payload=payload,
    )


@app.get("/documents/{record_id}", response_model=StoredDocumentResponse)
def get_document(record_id: int) -> StoredDocumentResponse:
    stored_document = database.get_document(record_id)
    if stored_document is None:
        raise HTTPException(status_code=404, detail="Document not found.")

    return StoredDocumentResponse(
        record_id=stored_document.record_id,
        schema_document=str(get_schema_document_path()),
        payload=stored_document.payload,
        created_at=stored_document.created_at,
    )


@app.exception_handler(DocumentValidationConfigurationError)
async def document_validation_configuration_error_handler(_, exc):
    return JSONResponse(status_code=500, content={"detail": str(exc)})
