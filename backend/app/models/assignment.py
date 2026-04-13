from sqlalchemy import Column, Integer, TIMESTAMP, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import ENUM as PgEnum

from app.models.base import Base
from app.models.enums import AssignmentStatus, TransportStatus

class DeliveryAssignment(Base):
    __tablename__ = 'delivery_assignment'

    assignment_id = Column(Integer, primary_key=True, autoincrement=True)
    shipment_id = Column(Integer, ForeignKey('shipment.shipment_id', ondelete='CASCADE'), nullable=False)
    agent_id = Column(Integer, ForeignKey('delivery_agent.agent_id', ondelete='RESTRICT'), nullable=False)
    status = Column(PgEnum(AssignmentStatus, name='assignment_status', create_type=False), default=AssignmentStatus.ASSIGNED)
    assigned_date = Column(TIMESTAMP, server_default=func.now())
    delivery_completion_date = Column(TIMESTAMP, nullable=True)

    shipment = relationship("Shipment", back_populates="assignments")
    agent = relationship("DeliveryAgent", back_populates="assignments")


class Transport(Base):
    __tablename__ = 'transport'

    transport_id = Column(Integer, primary_key=True, autoincrement=True)
    shipment_id = Column(Integer, ForeignKey('shipment.shipment_id', ondelete='CASCADE'), nullable=False)
    vehicle_id = Column(Integer, ForeignKey('vehicle.vehicle_id', ondelete='RESTRICT'), nullable=False)
    route_id = Column(Integer, ForeignKey('route.route_id', ondelete='RESTRICT'), nullable=False)
    status = Column(PgEnum(TransportStatus, name='transport_status', create_type=False), default=TransportStatus.SCHEDULED)
    departure_time = Column(TIMESTAMP, nullable=True)
    arrival_time = Column(TIMESTAMP, nullable=True)

    __table_args__ = (UniqueConstraint('shipment_id', 'vehicle_id', 'route_id', name='uq_transport'),)

    shipment = relationship("Shipment", back_populates="transports")
    vehicle = relationship("Vehicle", back_populates="transports")
    route = relationship("Route", back_populates="transports")


class ShipmentWarehouse(Base):
    __tablename__ = 'shipment_warehouse'

    shipment_id = Column(Integer, ForeignKey('shipment.shipment_id', ondelete='CASCADE'), primary_key=True)
    warehouse_id = Column(Integer, ForeignKey('warehouse.warehouse_id', ondelete='CASCADE'), primary_key=True)
    arrival_date = Column(TIMESTAMP, server_default=func.now())
    departure_date = Column(TIMESTAMP, nullable=True)

    shipment = relationship("Shipment", back_populates="warehouse_links")
    warehouse = relationship("Warehouse", back_populates="shipments")
