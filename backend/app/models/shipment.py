from sqlalchemy import Column, Integer, String, TIMESTAMP, ForeignKey, Numeric, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import ENUM as PgEnum

from app.models.base import Base
from app.models.enums import ShipmentStatus, TrackingStatus

class Shipment(Base):
    __tablename__ = 'shipment'

    shipment_id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey('customer.customer_id', ondelete='RESTRICT'), nullable=False)
    receiver_name = Column(String(100), nullable=False)
    destination_city = Column(String(50), nullable=False)
    booking_date = Column(TIMESTAMP, server_default=func.now())
    delivery_date = Column(TIMESTAMP, nullable=True)
    status = Column(PgEnum(ShipmentStatus, name='shipment_status', create_type=False), default=ShipmentStatus.PENDING)

    customer = relationship("Customer", back_populates="shipments")
    packages = relationship("Package", back_populates="shipment", cascade="all, delete-orphan")
    trackings = relationship("Tracking", back_populates="shipment", cascade="all, delete-orphan")
    assignments = relationship("DeliveryAssignment", back_populates="shipment", cascade="all, delete-orphan")
    transports = relationship("Transport", back_populates="shipment", cascade="all, delete-orphan")
    warehouse_links = relationship("ShipmentWarehouse", back_populates="shipment", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="shipment")


class Package(Base):
    __tablename__ = 'package'

    shipment_id = Column(Integer, ForeignKey('shipment.shipment_id', ondelete='CASCADE'), primary_key=True)
    package_id = Column(Integer, primary_key=True, autoincrement=True)
    weight = Column(Numeric(10, 3), nullable=False)
    dimensions = Column(String(100))
    fragile_flag = Column(Boolean, default=False)

    shipment = relationship("Shipment", back_populates="packages")


class Tracking(Base):
    __tablename__ = 'tracking'

    tracking_id = Column(Integer, primary_key=True, autoincrement=True)
    shipment_id = Column(Integer, ForeignKey('shipment.shipment_id', ondelete='CASCADE'), nullable=False)
    location = Column(String(255))
    status = Column(PgEnum(TrackingStatus, name='tracking_status', create_type=False), default=TrackingStatus.PENDING)
    remarks = Column(Text)
    timestamp = Column(TIMESTAMP, server_default=func.now())
    warehouse_id = Column(Integer, ForeignKey('warehouse.warehouse_id', ondelete='SET NULL'), nullable=True)

    shipment = relationship("Shipment", back_populates="trackings")
    warehouse = relationship("Warehouse", back_populates="trackings")
