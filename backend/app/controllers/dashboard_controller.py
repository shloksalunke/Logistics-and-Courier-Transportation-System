from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.config.database import get_db
from app.schemas.shipment_schema import DashboardSummaryResponse
from app.services.dashboard_service import get_dashboard_summary, get_admin_dashboard_summary

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary_endpoint(db: Session = Depends(get_db)):
    return get_dashboard_summary(db)

@router.get("/admin/summary", response_model=dict)
def get_admin_dashboard_summary_endpoint(db: Session = Depends(get_db)):
    """Admin-specific dashboard with additional metrics"""
    return get_admin_dashboard_summary(db)
