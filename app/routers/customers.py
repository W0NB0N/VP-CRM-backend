from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.customer import Customer, Prescription
from app.models.admin import Admin
from app.schemas.core import Customer as CustomerSchema, CustomerCreate, Prescription as PrescriptionSchema, PrescriptionCreate
from app.routers.auth import get_current_admin

router = APIRouter(
    prefix="/customers", 
    tags=["customers"],
    dependencies=[Depends(get_current_admin)]
)

@router.post("/", response_model=CustomerSchema)
def create_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    db_customer = db.query(Customer).filter(Customer.phone == customer.phone).first()
    if db_customer:
        raise HTTPException(status_code=400, detail="Customer with this phone already exists")
    
    new_customer = Customer(**customer.model_dump())
    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)
    return new_customer

@router.get("/", response_model=List[CustomerSchema])
def read_customers(skip: int = 0, limit: int = 100, search: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Customer)
    if search:
        query = query.filter(
            (Customer.name.ilike(f"%{search}%")) | 
            (Customer.phone.ilike(f"%{search}%"))
        )
    return query.offset(skip).limit(limit).all()

@router.get("/{customer_id}", response_model=CustomerSchema)
def read_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@router.post("/{customer_id}/prescriptions", response_model=PrescriptionSchema)
def create_prescription(
    customer_id: int, 
    prescription: PrescriptionCreate, 
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
        
    # Remove customer_id from schema if present as we use URL param
    pres_data = prescription.model_dump(exclude={'customer_id'})
    new_prescription = Prescription(**pres_data, customer_id=customer_id)
    
    db.add(new_prescription)
    db.commit()
    db.refresh(new_prescription)
    return new_prescription
