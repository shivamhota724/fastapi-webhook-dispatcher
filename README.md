# Webhook Delivery Service (FastAPI)

Event-driven HTTP webhook dispatcher with per-endpoint signing secrets, canonical JSON payload signing, HMAC-SHA256 verification, and delivery logging.

## Run Locally

```bash
pip install fastapi uvicorn httpx pydantic
uvicorn main:app --reload