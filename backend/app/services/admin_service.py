from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi import HTTPException
from app.schemas.admin_schema import AssignmentCreate

def assign_delivery_agent(db: Session, data: AssignmentCreate):
    try:
        # Log the incoming request for debugging
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"Assignment request: shipment={data.shipment_id}, agent={data.agent_id}, vehicle={data.vehicle_id}, route={data.route_id}")
        
        # Verify agent exists and check status before calling SP
        agent_check = db.execute(text("""
            SELECT availability_status FROM delivery_agent WHERE agent_id = :agent_id
        """), {"agent_id": data.agent_id}).first()
        
        if not agent_check:
            raise Exception(f"Agent ID {data.agent_id} not found in system")
        
        logger.info(f"Agent {data.agent_id} current status: {agent_check[0]}")
        
        # Verify shipment exists
        shipment_check = db.execute(text("""
            SELECT status FROM shipment WHERE shipment_id = :shipment_id
        """), {"shipment_id": data.shipment_id}).first()
        
        if not shipment_check:
            raise Exception(f"Shipment ID {data.shipment_id} not found in system")
        
        # Verify vehicle exists
        vehicle_check = db.execute(text("""
            SELECT status FROM vehicle WHERE vehicle_id = :vehicle_id
        """), {"vehicle_id": data.vehicle_id}).first()
        
        if not vehicle_check:
            raise Exception(f"Vehicle ID {data.vehicle_id} not found in system")
        
        # Now call the stored procedure
        query = text("""
            SELECT * FROM sp_assign_delivery_agent(
                :p_shipment_id,
                :p_agent_id,
                :p_vehicle_id,
                :p_route_id
            )
        """)
        
        result = db.execute(query, {
            "p_shipment_id": data.shipment_id,
            "p_agent_id": data.agent_id,
            "p_vehicle_id": data.vehicle_id,
            "p_route_id": data.route_id
        }).mappings().first()
        
        db.commit()
        
        if result and ("not available" in result['p_message'] or "not active" in result['p_message'] or "Error" in result['p_message']):
            logger.error(f"Assignment failed: {result['p_message']}")
            raise HTTPException(status_code=400, detail=result['p_message'])
        
        logger.info(f"Assignment successful: {result['p_message']}")
        return {
            "assignment_id": result['p_assignment_id'],
            "message": result['p_message']
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Assignment error: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

def calculate_agent_ratings(db: Session):
    try:
        result = db.execute(text("SELECT sp_calculate_agent_ratings() as msg")).scalar()
        db.commit()
        return {"message": result}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

def process_pending_payments(db: Session):
    try:
        result = db.execute(text("SELECT sp_process_pending_payments() as msg")).scalar()
        db.commit()
        return {"message": result}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

def archive_old_shipments(db: Session, months_old: int = 6):
    try:
        result = db.execute(text("SELECT sp_archive_old_shipments(:limit) as msg"), {"limit": months_old}).scalar()
        db.commit()
        return {"message": result}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

def generate_monthly_revenue(db: Session, year: int, month: int):
    try:
        results = db.execute(text("SELECT * FROM sp_generate_monthly_revenue(:y, :m)"), {"y": year, "m": month}).mappings().all()
        return [dict(r) for r in results]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def get_agents(db: Session):
    """Get all agents with their detailed information"""
    query = text("""
        SELECT 
            ua.user_id as agent_id,
            ua.name,
            ua.email,
            ua.phone,
            da.role as agent_type,
            da.availability_status as status,
            da.total_deliveries,
            da.rating,
            COALESCE(ba.bike_license_no, ta.truck_license_no) as license_no,
            COALESCE(ba.max_load_small, ta.heavy_capacity) as capacity
        FROM user_account ua
        JOIN delivery_agent da ON ua.user_id = da.agent_id
        LEFT JOIN bike_agent ba ON da.agent_id = ba.agent_id
        LEFT JOIN truck_agent ta ON da.agent_id = ta.agent_id
        ORDER BY ua.user_id
    """)
    return [dict(r) for r in db.execute(query).mappings().all()]

def get_vehicles(db: Session):
    return [dict(r) for r in db.execute(text("SELECT vehicle_id as id, type, registration_no as name FROM VEHICLE")).mappings().all()]

def get_routes(db: Session):
    return [dict(r) for r in db.execute(text("SELECT route_id as id, CONCAT(origin, ' -> ', destination) as name FROM ROUTE")).mappings().all()]
