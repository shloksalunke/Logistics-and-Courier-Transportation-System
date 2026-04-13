from sqlalchemy import Column, Integer, TIMESTAMP, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import ENUM as PgEnum

from app.models.base import Base
from app.models.enums import PaymentMode, PaymentStatus, PayerType

class Payment(Base):
    __tablename__ = 'payment'

    payment_id = Column(Integer, primary_key=True, autoincrement=True)
    shipment_id = Column(Integer, ForeignKey('shipment.shipment_id', ondelete='RESTRICT'), nullable=False)
    payer_id = Column(Integer, nullable=False) # Not FK because payer can be Customer or Admin (union)
    payer_type = Column(PgEnum(PayerType, name='payer_type', create_type=False), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    mode = Column(PgEnum(PaymentMode, name='payment_mode', create_type=False), nullable=False)
    status = Column(PgEnum(PaymentStatus, name='payment_status', create_type=False), default=PaymentStatus.PENDING)
    payment_date = Column(TIMESTAMP, nullable=True)
    transaction_date = Column(TIMESTAMP, server_default=func.now())

    shipment = relationship("Shipment", back_populates="payments")
