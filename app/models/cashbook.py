from sqlalchemy import Column, Integer, String, Date, Numeric, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database import Base

class Cashbook(Base):
    __tablename__ = "cashbook"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    type = Column(String, nullable=False) # Credit, Debit
    amount = Column(Numeric(10, 2), nullable=False)
    method = Column(String) # Cash, Card, UPI
    note = Column(Text)
    
    # Optional link to payment/sale if automated
    payment_id = Column(Integer, ForeignKey("payments.id"), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
