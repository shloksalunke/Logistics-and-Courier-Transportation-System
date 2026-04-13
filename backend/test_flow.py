from fastapi.testclient import TestClient
from app.main import app
import json

client = TestClient(app)

print("--- TESTING BACKEND REGISTRATION ACCURACY ---")
# 1. Test Courier Registration without strict EmailStr causing 422 
agent_payload = {
    "name": "Test Agent",
    "email": "testagent", # Missing the @domain.com! Formerly this caused 422.
    "phone": "555-0199",
    "password": "securepass",
    "agent_role": "GENERAL"
}

# The route in auth_controller is /auth/register/agent
response = client.post("/auth/register/agent", json=agent_payload)
# It should theoretically return 500 if DB is off, or 200, or 400 (if email registered)
# However, if it returns 422, the schema relax failed.
print(f"Agent Registration Status Code: {response.status_code}")
if response.status_code == 422:
    print("FAILED! Pydantic Validation killed request:")
    print(json.dumps(response.json(), indent=2))
else:
    print(f"SUCCESS! Bypassed Pydantic Validation. Response: {response.json()}")

print("\n--- TESTING BACKEND PAYMENT ACCURACY ---")
# 2. Test Payment validation endpoint
payment_payload = {
    "shipment_id": 1,
    "amount": 105.50,
    "mode": "CARD",
    "payer_id": 1,
    "payer_type": "CUSTOMER"
}

response2 = client.post("/payments/process", json=payment_payload)
print(f"Payment Processing Status Code: {response2.status_code}")
if response2.status_code == 422:
    print("FAILED! Pydantic Validation killed request:")
    print(json.dumps(response2.json(), indent=2))
else:
    print(f"SUCCESS! Payload accepted. Response: {response2.json()}")
