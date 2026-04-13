from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.schemas.payment_schema import PaymentProcessCreate, PaymentResponse
from app.services.payment_service import process_payment

router = APIRouter(prefix="/payments", tags=["Payments"])

@router.post("/process", response_model=PaymentResponse)
def process_payment_endpoint(payment_data: PaymentProcessCreate, db: Session = Depends(get_db)):
    return process_payment(db, payment_data)
