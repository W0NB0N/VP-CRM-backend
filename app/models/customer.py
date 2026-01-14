from sqlalchemy import Column, Integer, String, Date, Text, ForeignKey, JSON, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    phone = Column(String, unique=True, index=True, nullable=False)
    gender = Column(String)
    dob = Column(Date)
    age = Column(Integer) # Optional snapshot or calculated, better to store DOB
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    prescriptions = relationship("Prescription", back_populates="customer", cascade="all, delete-orphan")
    sales = relationship("Sale", back_populates="customer")

class Prescription(Base):
    __tablename__ = "prescriptions"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    date = Column(Date, nullable=False)
    type = Column(String) # Specs / Contact Lens
    doctor_name = Column(String)
    
    # Storing power details as JSON for flexibility
    # Structure: { "sph": "+1.0", "cyl": "-0.5", ... }
    right_eye = Column(JSON) 
    left_eye = Column(JSON)
    
    # Additional common fields
    pd = Column(String) # Pupillary Distance
    psm = Column(String)
    fh = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer", back_populates="prescriptions")
    sales = relationship("Sale", back_populates="prescription")
