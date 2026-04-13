from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from app.config.database import get_db
from app.schemas.admin_schema import AssignmentCreate, AssignmentResponse, SystemJobResponse, RevenueReportResponse
import app.services.admin_service as admin_srv

router = APIRouter(prefix="/admin", tags=["Admin Controls"])

@router.post("/assign", response_model=AssignmentResponse)
def assign_agent_endpoint(data: AssignmentCreate, db: Session = Depends(get_db)):
    return admin_srv.assign_delivery_agent(db, data)

@router.post("/jobs/calculate-ratings", response_model=SystemJobResponse)
def run_ratings_job(db: Session = Depends(get_db)):
    return admin_srv.calculate_agent_ratings(db)

@router.post("/jobs/process-payments", response_model=SystemJobResponse)
def run_payments_job(db: Session = Depends(get_db)):
    return admin_srv.process_pending_payments(db)

@router.post("/jobs/archive-shipments", response_model=SystemJobResponse)
def run_archive_job(months: int = Query(6, description="Archive shipments older than this many months"), db: Session = Depends(get_db)):
    return admin_srv.archive_old_shipments(db, months)

@router.get("/reports/revenue", response_model=List[RevenueReportResponse])
def get_revenue_report(year: int, month: int, db: Session = Depends(get_db)):
    return admin_srv.generate_monthly_revenue(db, year, month)

@router.get("/data/agents")
def get_agents(db: Session = Depends(get_db)):
    return admin_srv.get_agents(db)

@router.get("/data/vehicles")
def get_vehicles(db: Session = Depends(get_db)):
    return admin_srv.get_vehicles(db)

@router.get("/data/routes")
def get_routes(db: Session = Depends(get_db)):
    return admin_srv.get_routes(db)

