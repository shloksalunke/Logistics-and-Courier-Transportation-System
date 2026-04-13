from sqlalchemy import Column, Integer, String, TIMESTAMP, ForeignKey, Numeric, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import ENUM as PgEnum

from app.models.base import Base
from app.models.enums import UserRole, AgentRole, AgentAvailability

class UserAccount(Base):
    __tablename__ = 'user_account'

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    phone = Column(String(15), nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(PgEnum(UserRole, name='user_role', create_type=False), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # We can use single-table inheritance or just plain joins
    # Since DB models enforce disjoint mapping with 1-1 foreign keys, we'll model standard 1-to-1 relationships.
    customer = relationship("Customer", back_populates="user", uselist=False, cascade="all, delete")
    admin = relationship("AdminUser", back_populates="user", uselist=False, cascade="all, delete")
    agent = relationship("DeliveryAgent", back_populates="user", uselist=False, cascade="all, delete")


class Customer(Base):
    __tablename__ = 'customer'

    customer_id = Column(Integer, ForeignKey('user_account.user_id', ondelete='CASCADE'), primary_key=True)
    address = Column(String(255))
    city = Column(String(50))
    total_shipments = Column(Integer, default=0)

    user = relationship("UserAccount", back_populates="customer")
    shipments = relationship("Shipment", back_populates="customer")


class AdminUser(Base):
    __tablename__ = 'admin_user'

    admin_id = Column(Integer, ForeignKey('user_account.user_id', ondelete='CASCADE'), primary_key=True)
    department = Column(String(100))

    user = relationship("UserAccount", back_populates="admin")


class DeliveryAgent(Base):
    __tablename__ = 'delivery_agent'

    agent_id = Column(Integer, ForeignKey('user_account.user_id', ondelete='CASCADE'), primary_key=True)
    role = Column(PgEnum(AgentRole, name='agent_role', create_type=False), nullable=False)
    availability_status = Column(PgEnum(AgentAvailability, name='agent_availability', create_type=False), default=AgentAvailability.AVAILABLE)
    total_deliveries = Column(Integer, default=0)
    rating = Column(Numeric(3, 2), default=0.00)

    user = relationship("UserAccount", back_populates="agent")
    bike_details = relationship("BikeAgent", back_populates="agent", uselist=False, cascade="all, delete")
    truck_details = relationship("TruckAgent", back_populates="agent", uselist=False, cascade="all, delete")
    assignments = relationship("DeliveryAssignment", back_populates="agent")


class BikeAgent(Base):
    __tablename__ = 'bike_agent'

    agent_id = Column(Integer, ForeignKey('delivery_agent.agent_id', ondelete='CASCADE'), primary_key=True)
    bike_license_no = Column(String(50), nullable=False)
    max_load_small = Column(Numeric(5, 2))

    agent = relationship("DeliveryAgent", back_populates="bike_details")


class TruckAgent(Base):
    __tablename__ = 'truck_agent'

    agent_id = Column(Integer, ForeignKey('delivery_agent.agent_id', ondelete='CASCADE'), primary_key=True)
    truck_license_no = Column(String(50), nullable=False)
    heavy_capacity = Column(Numeric(8, 2))

    agent = relationship("DeliveryAgent", back_populates="truck_details")
