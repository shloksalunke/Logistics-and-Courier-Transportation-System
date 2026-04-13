from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class AssignmentCreate(BaseModel):
    shipment_id: int
    agent_id: int
    vehicle_id: int
    route_id: int

class AssignmentResponse(BaseModel):
    message: str
    assignment_id: Optional[int] = None

class SystemJobResponse(BaseModel):
    message: str

class RevenueReportRequest(BaseModel):
    year: int
    month: int

class RevenueReportResponse(BaseModel):
    customer_id: int
    customer_name: str
    total_amount: float
