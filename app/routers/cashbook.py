from datetime import date
from typing import List, Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.cashbook import Cashbook
from app.schemas.core import Cashbook as CashbookSchema, CashbookCreate
from app.routers.auth import get_current_admin

router = APIRouter(
    prefix="/cashbook", 
    tags=["cashbook"],
    dependencies=[Depends(get_current_admin)]
)

@router.post("/", response_model=CashbookSchema)
def create_entry(entry: CashbookCreate, db: Session = Depends(get_db)):
    db_entry = Cashbook(**entry.model_dump())
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry

@router.get("/", response_model=List[CashbookSchema])
def read_cashbook(
    skip: int = 0, 
    limit: int = 100, 
    start_date: Optional[date] = None, 
    end_date: Optional[date] = None,
    type: Optional[str] = None,
    method: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Cashbook)
    
    if start_date:
        query = query.filter(Cashbook.date >= start_date)
    if end_date:
        query = query.filter(Cashbook.date <= end_date)
    if type and type != "All":
        query = query.filter(Cashbook.type == type)
    if method and method != "All":
        query = query.filter(Cashbook.method == method)
        
    return query.order_by(Cashbook.date.desc()).offset(skip).limit(limit).all()

@router.get("/summary")
def get_cashbook_summary(db: Session = Depends(get_db)):
    total_credit = db.query(func.sum(Cashbook.amount)).filter(Cashbook.type == "Credit").scalar() or 0
    total_debit = db.query(func.sum(Cashbook.amount)).filter(Cashbook.type == "Debit").scalar() or 0
    net_earnings = total_credit - total_debit
    
    return {
        "total_credit": total_credit,
        "total_debit": total_debit,
        "net_earnings": net_earnings
    }
