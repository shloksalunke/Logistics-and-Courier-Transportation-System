from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import HTTPException
from app.schemas.payment_schema import PaymentProcessCreate

def process_payment(db: Session, payment_data: PaymentProcessCreate):
    try:
        query = text("""
            SELECT * FROM sp_process_payment(
                :p_shipment_id,
                :p_payer_id,
                :p_payer_type,
                :p_amount,
                :p_mode
            )
        """)
        
        result = db.execute(query, {
            "p_shipment_id": payment_data.shipment_id,
            "p_payer_id": payment_data.payer_id,
            "p_payer_type": payment_data.payer_type.value,
            "p_amount": payment_data.amount,
            "p_mode": payment_data.mode.value
        }).mappings().first()
        
        db.commit()
        
        # Fixed: Added proper parentheses to prevent operator precedence issues
        if result and ("Error" in result['p_message'] or "already completed" in result['p_message'] or "not found" in result['p_message']):
            raise HTTPException(status_code=400, detail=result['p_message'])
            
        return {
            "payment_id": result['p_payment_id'],
            "message": result['p_message']
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
