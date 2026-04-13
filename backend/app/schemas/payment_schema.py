from pydantic import BaseModel
from app.models.enums import PaymentMode, PayerType

class PaymentProcessCreate(BaseModel):
    shipment_id: int
    payer_id: int
    payer_type: PayerType
    amount: float
    mode: PaymentMode

class PaymentResponse(BaseModel):
    payment_id: int
    message: str
