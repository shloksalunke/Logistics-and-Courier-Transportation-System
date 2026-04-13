from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.schemas.shipment_schema import ShipmentCreate, ShipmentResponse, ShipmentDetailsResponse, ShipmentStatusUpdate
from app.services.shipment_service import create_shipment, get_shipment_details, update_shipment_status, search_shipments

router = APIRouter(prefix="/shipments", tags=["Shipments"])

@router.post("/", response_model=ShipmentResponse)
def create_new_shipment(shipment_data: ShipmentCreate, db: Session = Depends(get_db)):
    return create_shipment(db, shipment_data)

@router.get("/search", response_model=List[dict])
def search_shipments_endpoint(q: str = Query("", description="Search term"), db: Session = Depends(get_db)):
    return search_shipments(db, q)

@router.get("/{shipment_id}", response_model=ShipmentDetailsResponse)
def get_shipment(shipment_id: int, db: Session = Depends(get_db)):
    return get_shipment_details(db, shipment_id)

@router.put("/{shipment_id}/status")
def update_status(shipment_id: int, status_data: ShipmentStatusUpdate, db: Session = Depends(get_db)):
    return update_shipment_status(db, shipment_id, status_data)
