from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import HTTPException
from app.schemas.shipment_schema import ShipmentCreate, ShipmentStatusUpdate
from app.models.shipment import Shipment, Tracking
from app.models.users import Customer, UserAccount

def create_shipment(db: Session, shipment_data: ShipmentCreate):
    # Use the PostgreSQL stored procedure sp_create_shipment
    try:
        query = text("""
            SELECT * FROM sp_create_shipment(
                :p_customer_id, 
                :p_receiver_name, 
                :p_destination_city, 
                :p_weight, 
                :p_dimensions, 
                :p_fragile_flag
            )
        """)
        
        result = db.execute(query, {
            "p_customer_id": shipment_data.customer_id,
            "p_receiver_name": shipment_data.receiver_name,
            "p_destination_city": shipment_data.destination_city,
            "p_weight": shipment_data.weight,
            "p_dimensions": shipment_data.dimensions or "",
            "p_fragile_flag": shipment_data.fragile_flag
        }).mappings().first()
        
        db.commit()
        
        if result and "Error" in result['p_message']:
            raise HTTPException(status_code=400, detail=result['p_message'])
            
        return {
            "shipment_id": result['p_shipment_id'],
            "message": result['p_message']
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

def get_shipment_details(db: Session, shipment_id: int):
    try:
        # Using sp_get_shipment_details which returns a TABLE
        query = text("SELECT * FROM sp_get_shipment_details(:p_shipment_id)")
        results = db.execute(query, {"p_shipment_id": shipment_id}).mappings().all()
        
        if not results:
            raise HTTPException(status_code=404, detail="Shipment not found")
            
        # The procedure returns multiple rows if there are multiple tracking/payment records
        # Aggregate the results into a clean dictionary
        first_row = results[0]
        
        response = {
            "shipment_id": first_row.shipment_id,
            "status": first_row.status,
            "booking_date": first_row.booking_date,
            "receiver_name": first_row.receiver_name,
            "destination_city": first_row.destination_city,
            "customer_name": first_row.customer_name,
            "tracking_history": []
        }
        
        # Deduplicate tracking history
        tracking_ids = set()
        for row in results:
            if row.tracking_id and row.tracking_id not in tracking_ids:
                response["tracking_history"].append({
                    "location": row.location,
                    "status": row.tracking_status,
                    "remarks": row.remarks,
                    "timestamp": row.tracking_time
                })
                tracking_ids.add(row.tracking_id)
                
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def update_shipment_status(db: Session, shipment_id: int, status_data: ShipmentStatusUpdate):
    try:
        query = text("""
            SELECT * FROM sp_update_shipment_status(
                :p_shipment_id,
                :p_new_status,
                :p_location,
                :p_remarks
            )
        """)
        
        result = db.execute(query, {
            "p_shipment_id": shipment_id,
            "p_new_status": status_data.new_status.value,
            "p_location": status_data.location,
            "p_remarks": status_data.remarks
        }).mappings().first()
        
        db.commit()
        return {"shipment_id": shipment_id, "message": result["p_message"]}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

def search_shipments(db: Session, search_term: str):
    query = text("SELECT * FROM sp_search_shipments(:p_search_term)")
    results = db.execute(query, {"p_search_term": search_term}).mappings().all()
    return [dict(r) for r in results]
