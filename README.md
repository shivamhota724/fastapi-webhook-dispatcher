Distributed Webhook Delivery Engine

An asynchronous webhook ingestion and event-dispatch service built with FastAPI, AsyncIO, and HTTPX. Designed to reliably route real-time JSON event payloads to subscribed webhook endpoints with cryptographic payload signing and constant-time signature verification.

Features

• Endpoint Subscription Management: Register and list subscriber webhook URLs mapped to specific event types (POST /endpoints, GET /endpoints) with strict URL validation via Pydantic (HttpUrl).
• Asynchronous Event Dispatch: Non-blocking HTTP delivery using httpx.AsyncClient so outbound webhook calls never block concurrent API requests.
• Cryptographic Payload Signing (HMAC-SHA256): Generates canonical JSON payloads (separators=(",", ":"), sort_keys=True) signed with per-endpoint 256-bit secrets (X-Webhook-Signature header).
• Constant-Time Verification & Built-In Receiver: Includes a /mock-receiver test endpoint using hmac.compare_digest to prevent timing attacks and verify end-to-end delivery locally.
• Fault-Isolated Delivery Logging: Captures HTTP status codes, delivery outcomes, and network errors per subscriber without crashing event ingestion.

Tech Stack

• Framework: FastAPI (Python 3.11+)
• HTTP Client: HTTPX (Async)
• Validation: Pydantic v2
• Security: Python hmac, hashlib, secrets
• Server: Uvicorn

Quickstart


1. Clone & Set Up Virtual Environment

bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>

python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install fastapi uvicorn httpx pydantic
Use code with caution.

2. Run the Server

bash
uvicorn main:app --reload
Use code with caution.
Open interactive Swagger API docs at: http://127.0.0.1:8000/docs

API Usage Example


1. Register a Webhook Endpoint

bash
curl -X POST "http://127.0.0.1:8000/endpoints" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://127.0.0.1:8000/mock-receiver",
    "event_type": "payment.success"
  }'
Use code with caution.

2. Trigger an Event

bash
curl -X POST "http://127.0.0.1:8000/events" \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "payment.success",
    "payload": {
      "order_id": "ORD-1042",
      "amount": 1499,
      "currency": "INR"
    }
  }'
Use code with caution.

3. Verify Signature on /mock-receiver

The built-in /mock-receiver endpoint automatically validates the incoming X-Webhook-Signature against the endpoint's secret and responds:
json
{
  "received": true,
  "signature_verified": true
}
Use code with caution.

Architecture & Roadmap

• [x] v1 (Current): Async FastAPI ingestion, Pydantic validation, HMAC-SHA256 signing, constant-time verification, and in-memory delivery logs.
• [ ] v2 (In Progress): Persistent storage using PostgreSQL + Async SQLAlchemy (endpoints, events, and delivery_logs tables).
• [ ] v3 (Planned): Decoupled background workers via Redis + ARQ, Idempotency-Key deduplication, exponential backoff retries, Dead Letter Queue (DLQ) replay, and full Docker Compose deployment.