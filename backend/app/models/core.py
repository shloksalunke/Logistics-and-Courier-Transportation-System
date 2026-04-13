from sqlalchemy import Column, Integer, String, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import ENUM as PgEnum

from app.models.base import Base
from app.models.enums import VehicleType, VehicleStatus

class Warehouse(Base):
    __tablename__ = 'warehouse'

    warehouse_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    city = Column(String(50), nullable=False)
    address = Column(String(255))
    capacity = Column(Integer, default=0)

    trackings = relationship("Tracking", back_populates="warehouse")
    shipments = relationship("ShipmentWarehouse", back_populates="warehouse")


class Vehicle(Base):
    __tablename__ = 'vehicle'

    vehicle_id = Column(Integer, primary_key=True, autoincrement=True)
    registration_no = Column(String(20), nullable=False, unique=True)
    type = Column(PgEnum(VehicleType, name='vehicle_type', create_type=False), nullable=False)
    capacity = Column(Numeric(8, 2))
    status = Column(PgEnum(VehicleStatus, name='vehicle_status', create_type=False), default=VehicleStatus.ACTIVE)

    transports = relationship("Transport", back_populates="vehicle")


class Route(Base):
    __tablename__ = 'route'

    route_id = Column(Integer, primary_key=True, autoincrement=True)
    origin = Column(String(100), nullable=False)
    destination = Column(String(100), nullable=False)
    distance_km = Column(Numeric(8, 2))

    transports = relationship("Transport", back_populates="route")
