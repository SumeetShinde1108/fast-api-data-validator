# Document Validation And Storage Service

This project exposes a small FastAPI service that validates incoming JSON payloads against a schema document and saves valid payloads into SQLite.

## What it does

- Loads a JSON Schema document from `docs/request_schema.json`
- Validates each incoming request body against that document
- Serializes valid payloads and stores them in `data/app.db`
- Returns the database record id for saved payloads
- Returns detailed validation errors for invalid payloads

## Project structure

```text
app/
  config.py
  database.py
  main.py
  models.py
docs/
  request_schema.json
tests/
  test_validation.py
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

## Endpoints

- `GET /health`
- `POST /documents`
- `GET /documents/{record_id}`

## Example request

```json
{
  "document_id": "INV-1001",
  "customer_email": "customer@example.com",
  "amount": 149.99,
  "currency": "USD",
  "items": [
    {
      "sku": "SKU-RED-001",
      "quantity": 2
    }
  ]
}
```

## Notes

- To use a different schema document, set `SCHEMA_DOCUMENT_PATH`.
- To use a different SQLite file, set `DATABASE_PATH`.
- The default validator uses JSON Schema Draft 2020-12 with format checking.
