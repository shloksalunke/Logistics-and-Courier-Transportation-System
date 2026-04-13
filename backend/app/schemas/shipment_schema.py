from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.enums import ShipmentStatus, TrackingStatus

class ShipmentCreate(BaseModel):
    customer_id: int
    receiver_name: str
    destination_city: str
    weight: float
    dimensions: Optional[str] = None
    fragile_flag: bool = False

class ShipmentResponse(BaseModel):
    shipment_id: int
    message: str

class ShipmentStatusUpdate(BaseModel):
    new_status: ShipmentStatus
    location: str
    remarks: str

class TrackingHistory(BaseModel):
    location: str
    status: TrackingStatus
    remarks: Optional[str]
    timestamp: datetime

    class Config:
        from_attributes = True

class ShipmentDetailsResponse(BaseModel):
    shipment_id: int
    status: ShipmentStatus
    booking_date: datetime
    receiver_name: str
    destination_city: str
    customer_name: str
    tracking_history: List[TrackingHistory] = []
    
    class Config:
        from_attributes = True

class DashboardSummaryResponse(BaseModel):
    total_shipments: int
    pending: int
    in_transit: int
    delivered: int
    cancelled: int
    total_customers: int
    available_agents: int
    total_agents: int
    active_vehicles: int
    total_revenue: float
