# from fastapi import FastAPI

# app = FastAPI()

# @app.get("/health")
# def health_check():
#     return {"status" : "healthy"}

from fastapi import FastAPI, Request
from pydantic import BaseModel, HttpUrl
import uuid
import secrets
import hmac
import hashlib
import json
import httpx

app = FastAPI()                                 #created a variable app , and assigned the object FastAPI()

endpoints_db = []
delivery_logs_db = []                           #list containing dictionaries, delivery log list

class EndpointCreate(BaseModel):                #input structure, using class- basemodel
    url : HttpUrl                               #HttpUrl in place of str so FastAPI automatically rejects garbage strings like "not-a-url" with a 422 Unprocessable Entity error
    event_type : str

@app.post("/endpoints", status_code=201)         #create post endpoint
def create_endpoint(data : EndpointCreate):

    endpoint = {                                #create endpoint record
        "url" : str(data.url),
        "event_type" : data.event_type,
        "id" : str(uuid.uuid4()),
        "secret" : secrets.token_hex(32),
    }

    endpoints_db.append(endpoint)               #store endpoint

    return endpoint                             #return endpoint

@app.get("/endpoints")
def get_endpoints():
    return endpoints_db

class EventCreate(BaseModel):
    event_type: str
    payload: dict


@app.post("/events")
async def create_event(data: EventCreate):

    async with httpx.AsyncClient() as client:

        for endpoint in endpoints_db:

        # Check whether the endpoint subscribes to this event
            if endpoint["event_type"] == data.event_type:

                # Convert payload into JSON bytes
                payload_json = json.dumps(      #converts a Python dictionary into a JSON string
                    data.payload,
                    separators=(",", ":"),
                    sort_keys=True
                ).encode("utf-8")               #converts that string into bytes

                # Generate HMAC-SHA256 signature
                signature = hmac.new(                       #Creates an HMAC
                endpoint["secret"].encode("utf-8"),         #encode - Converts secret into bytes
                    payload_json,                           #Message being signed
                    hashlib.sha256                          #Hashing algorithm
                ).hexdigest()                               #Returns signature as hexadecimal text

                # Send webhook
                try:
                    response = await client.post(
                        str(endpoint["url"]),
                        content=payload_json,
                        headers={
                            "Content-Type": "application/json",
                            "X-Webhook-Signature": signature
                        },
                        timeout=5.0
                    )

                    # Record delivery result
                    delivery_logs_db.append({
                        "endpoint_id": endpoint["id"],
                        "status_code": response.status_code,
                        "status": (
                            "success" if response.is_success else "failed"
                        )
                    })

                except httpx.RequestError as error:
                    delivery_logs_db.append({
                        "endpoint_id": endpoint["id"],
                        "status_code": None,
                        "status": "failed",
                        "error_type": type(error).__name__,
                        "error": str(error) or repr(error),
                    })

    return {
        "message": "Event processed",
        "delivery_logs": delivery_logs_db
    }


@app.post("/mock-receiver")
async def mock_receiver(request: Request):
    raw_body = await request.body()
    if not raw_body:
        return {"received": False, "error": "Empty request body"}

    signature = request.headers.get("X-Webhook-Signature", "")

    # Verify against the endpoint's secret if found in endpoints_db
    matched_endpoint = next(
        (ep for ep in endpoints_db if ep["url"].rstrip("/").endswith("/mock-receiver")),
        None,
    )
    verified = None
    if matched_endpoint:
        expected_sig = hmac.new(
            matched_endpoint["secret"].encode("utf-8"),
            raw_body,
            hashlib.sha256,
        ).hexdigest()
        verified = hmac.compare_digest(expected_sig, signature)

    try:
        body = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return {"received": False, "error": "Invalid JSON body"}

    print("Received webhook!", {"verified": verified, "body": body, "signature": signature})
    return {"received": True, "signature_verified": verified}



                