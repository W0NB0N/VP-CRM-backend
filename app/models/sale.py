from sqlalchemy import Column, Integer, String, Date, ForeignKey, Numeric, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    prescription_id = Column(Integer, ForeignKey("prescriptions.id"), nullable=True)
    
    sale_date = Column(Date, nullable=False)
    recall_date = Column(Date)
    
    subtotal = Column(Numeric(10, 2), default=0.0)
    discount_percent = Column(Numeric(5, 2), default=0.0)
    net_amount = Column(Numeric(10, 2), default=0.0)
    received_amount = Column(Numeric(10, 2), default=0.0)
    due_amount = Column(Numeric(10, 2), default=0.0) 
    
    status = Column(String, default="Pending") # Pending, Ready, Completed
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer", back_populates="sales")
    prescription = relationship("Prescription", back_populates="sales")
    items = relationship("SaleItem", back_populates="sale", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="sale", cascade="all, delete-orphan")

class SaleItem(Base):
    __tablename__ = "sale_items"

    id = Column(Integer, primary_key=True, index=True)
    sale_id = Column(Integer, ForeignKey("sales.id"), nullable=False)
    
    category = Column(String) # Product, Service
    item_type = Column(String) # Frames, Sunglass, Contact Lens, Eye Testing, Repair
    item_detail = Column(String) # Metal, Sheet, Color, etc.
    name = Column(String)
    note = Column(Text)
    price = Column(Numeric(10, 2))
    quantity = Column(Integer, default=1)
    amount = Column(Numeric(10, 2)) # price * quantity

    sale = relationship("Sale", back_populates="items")

class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    sale_id = Column(Integer, ForeignKey("sales.id"), nullable=False)
    
    amount = Column(Numeric(10, 2), nullable=False)
    method = Column(String) # Cash, Card, UPI
    date = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    sale = relationship("Sale", back_populates="payments")
