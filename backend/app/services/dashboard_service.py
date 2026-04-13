from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.shipment_schema import DashboardSummaryResponse

def get_dashboard_summary(db: Session):
    query = text("SELECT * FROM sp_get_dashboard_summary()")
    result = db.execute(query).mappings().first()
    
    if not result:
        return DashboardSummaryResponse(
            total_shipments=0, pending=0, in_transit=0, delivered=0,
            cancelled=0, total_customers=0, available_agents=0,
            total_agents=0, active_vehicles=0, total_revenue=0.0
        )
        
    return DashboardSummaryResponse(**result)

def get_admin_dashboard_summary(db: Session):
    """
    Get admin-specific dashboard metrics including:
    - Shipped metrics
    - Agent performance
    - Revenue data
    - Pending payments
    """
    try:
        # Get shipment statistics
        shipment_stats = db.execute(text("""
            SELECT 
                COUNT(*) as total_shipments,
                COUNT(CASE WHEN status = 'DELIVERED' THEN 1 END) as delivered_shipments,
                COUNT(CASE WHEN status = 'IN_TRANSIT' THEN 1 END) as in_transit_shipments,
                COUNT(CASE WHEN status = 'PENDING' THEN 1 END) as pending_shipments,
                COUNT(CASE WHEN status = 'CANCELLED' THEN 1 END) as cancelled_shipments
            FROM SHIPMENT
        """)).mappings().first()
        
        # Get agent statistics
        agent_stats = db.execute(text("""
            SELECT 
                COUNT(*) as total_agents,
                COUNT(CASE WHEN availability_status = 'AVAILABLE' THEN 1 END) as available_agents,
                COUNT(CASE WHEN availability_status = 'BUSY' THEN 1 END) as busy_agents,
                ROUND(AVG(rating)::numeric, 2) as avg_agent_rating
            FROM DELIVERY_AGENT
        """)).mappings().first()
        
        # Get payment statistics
        payment_stats = db.execute(text("""
            SELECT 
                COUNT(CASE WHEN status = 'COMPLETED' THEN 1 END) as completed_payments,
                COUNT(CASE WHEN status = 'PENDING' THEN 1 END) as pending_payments,
                COALESCE(SUM(CASE WHEN status = 'COMPLETED' THEN amount ELSE 0 END), 0) as total_revenue
            FROM PAYMENT
        """)).mappings().first()
        
        # Get vehicle statistics
        vehicle_stats = db.execute(text("""
            SELECT 
                COUNT(*) as total_vehicles,
                COUNT(CASE WHEN status = 'ACTIVE' THEN 1 END) as active_vehicles
            FROM VEHICLE
        """)).mappings().first()
        
        return {
            **dict(shipment_stats),
            **dict(agent_stats),
            **dict(payment_stats),
            **dict(vehicle_stats),
            "total_revenue": float(dict(payment_stats)["total_revenue"])
        }
    except Exception as e:
        print(f"Error fetching admin dashboard: {e}")
        return {
            "total_shipments": 0,
            "delivered_shipments": 0,
            "in_transit_shipments": 0,
            "pending_shipments": 0,
            "cancelled_shipments": 0,
            "total_agents": 0,
            "available_agents": 0,
            "busy_agents": 0,
            "avg_agent_rating": 0.0,
            "completed_payments": 0,
            "pending_payments": 0,
            "total_revenue": 0.0,
            "total_vehicles": 0,
            "active_vehicles": 0
        }
