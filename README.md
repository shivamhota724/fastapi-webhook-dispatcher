# Webhook Delivery Service (FastAPI)

An asynchronous webhook ingestion and delivery service built with FastAPI, AsyncIO, and HTTPX. It routes JSON event payloads to subscribed endpoints with per-endpoint secrets, canonical payload signing, and timing-safe signature verification.

## Features

- **Endpoint Management:** Register and list subscriber URLs and event types (`POST /endpoints`, `GET /endpoints`) with URL validation via Pydantic (`HttpUrl`) and per-subscriber 256-bit secrets.
- **Async Fan-Out Delivery:** Sends outbound webhooks using `httpx.AsyncClient` with per-request timeouts and isolated error handling.
- **HMAC-SHA256 Signing:** Serializes payloads deterministically (`sort_keys=True`, compact separators) and signs raw UTF-8 bytes in the `X-Webhook-Signature` header.
- **Signature Verification & Mock Receiver:** Includes `/mock-receiver` to inspect payloads and verify incoming signatures against raw request bytes using `hmac.compare_digest`.
- **Delivery Logging:** Records HTTP status codes, delivery outcomes, and `httpx.RequestError` diagnostics per subscriber.

## Tech Stack

- **Framework:** FastAPI
- **HTTP Client:** HTTPX (`AsyncClient`)
- **Validation:** Pydantic (`HttpUrl`, `BaseModel`)
- **Security:** `hmac`, `hashlib`, `secrets`
- **Server:** Uvicorn

## Quickstart

### 1. Clone and Set Up Virtual Environment

```bash
git clone [https://github.com/shivamhota724/fastapi-webhook-dispatcher.git](https://github.com/shivamhota724/fastapi-webhook-dispatcher.git)
cd fastapi-webhook-dispatcher
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn httpx pydantic
