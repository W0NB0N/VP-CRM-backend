from datetime import date
from typing import List, Optional
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.database import get_db
from app.models.sale import Sale, SaleItem, Payment
from app.models.cashbook import Cashbook
from app.models.customer import Customer
from app.schemas.core import Sale as SaleSchema, SaleCreate, DashboardStats
from app.routers.auth import get_current_admin

router = APIRouter(
    prefix="/sales", 
    tags=["sales"],
    dependencies=[Depends(get_current_admin)]
)

@router.post("/", response_model=SaleSchema)
def create_sale(sale: SaleCreate, db: Session = Depends(get_db)):
    # 1. Create Sale
    db_sale = Sale(
        customer_id=sale.customer_id,
        prescription_id=sale.prescription_id,
        sale_date=sale.sale_date,
        recall_date=sale.recall_date,
        subtotal=sale.subtotal,
        discount_percent=sale.discount_percent,
        net_amount=sale.net_amount,
        received_amount=sale.received_amount,
        due_amount=sale.due_amount,
        status=sale.status
    )
    db.add(db_sale)
    db.flush() # Flush to get ID
    
    # 2. Add Items
    for item in sale.items:
        db_item = SaleItem(
            sale_id=db_sale.id,
            category=item.category,
            name=item.name,
            note=item.note,
            price=item.price,
            quantity=item.quantity,
            amount=item.amount
        )
        db.add(db_item)
        
    # 3. Add Payments & Cashbook entries
    for payment in sale.payments:
        db_payment = Payment(
            sale_id=db_sale.id,
            amount=payment.amount,
            method=payment.method,
            date=payment.date
        )
        db.add(db_payment)
        db.flush()
        
        # Add to Cashbook
        db_cashbook = Cashbook(
            date=payment.date,
            type="Credit",
            amount=payment.amount,
            method=payment.method,
            note=f"Payment for Bill #{db_sale.id}",
            payment_id=db_payment.id
        )
        db.add(db_cashbook)
    
    db.commit()
    db.refresh(db_sale)
    return db_sale

@router.get("/", response_model=List[SaleSchema])
def read_sales(
    skip: int = 0, 
    limit: int = 100, 
    start_date: Optional[date] = None, 
    end_date: Optional[date] = None,
    status: Optional[str] = None,
    customer_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Sale)
    
    if start_date:
        query = query.filter(Sale.sale_date >= start_date)
    if end_date:
        query = query.filter(Sale.sale_date <= end_date)
    if status and status != "All":
        query = query.filter(Sale.status == status)
    if customer_id:
        query = query.filter(Sale.customer_id == customer_id)
        
    return query.order_by(Sale.sale_date.desc()).offset(skip).limit(limit).all()

from datetime import date, datetime
import pytz

@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    ist = pytz.timezone('Asia/Kolkata')
    today = datetime.now(ist).date()
    
    # Sales Stats
    def get_sales_sum(query_filter):
        result = db.query(func.sum(Sale.net_amount), func.count(Sale.id)).filter(query_filter).first()
        return {"amount": result[0] or 0, "count": result[1] or 0}

    todays_sales = get_sales_sum(Sale.sale_date == today)
    
    this_month_sales = get_sales_sum(
        (extract('month', Sale.sale_date) == today.month) & 
        (extract('year', Sale.sale_date) == today.year)
    )
    
    # Last month logic
    last_month_date = today.replace(day=1) # temp
    if today.month == 1:
        last_month_year = today.year - 1
        last_month = 12
    else:
        last_month_year = today.year
        last_month = today.month - 1
        
    last_month_sales = get_sales_sum(
        (extract('month', Sale.sale_date) == last_month) & 
        (extract('year', Sale.sale_date) == last_month_year)
    )
    
    # Total Due
    total_due = db.query(func.sum(Sale.due_amount)).scalar() or 0
    
    # Recent Sales
    recent_sales = db.query(Sale).order_by(Sale.sale_date.desc()).limit(5).all()
    
    # Recalls Today
    recalls_today = db.query(Customer).join(Sale).filter(Sale.recall_date == today).all()
    # Note: returning customers for recalls, might need specialized schema
    
    # Birthdays Today
    birthdays_today = db.query(Customer).filter(
        (extract('month', Customer.dob) == today.month) & 
        (extract('day', Customer.dob) == today.day)
    ).all()
    
    return {
        "todays_sales": todays_sales,
        "this_month_sales": this_month_sales,
        "last_month_sales": last_month_sales,
        "total_due": total_due,
        "recent_sales": recent_sales,
        "recalls_today": recalls_today, # Schema might need adjustment or list[Customer] is fine
        "birthdays_today": birthdays_today
    }

@router.patch("/{sale_id}/status", response_model=SaleSchema)
def update_sale_status(sale_id: int, status: str, db: Session = Depends(get_db)):
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")
    sale.status = status
    db.commit()
    db.refresh(sale)
    return sale

from app.schemas.core import PaymentCreate

@router.post("/{sale_id}/payments", response_model=SaleSchema)
def add_payment(sale_id: int, payment: PaymentCreate, db: Session = Depends(get_db)):
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")
        
    # Create Payment
    db_payment = Payment(
        sale_id=sale.id,
        amount=payment.amount,
        method=payment.method,
        date=payment.date
    )
    db.add(db_payment)
    db.flush()
    
    # Update Sale Totals
    sale.received_amount = (sale.received_amount or 0) + payment.amount
    sale.due_amount = (sale.net_amount or 0) - sale.received_amount
    
    # Update Status if fully paid
    if sale.due_amount <= 0:
        sale.status = "Completed"
        sale.due_amount = 0 # Prevent negative due
        
    # Create Cashbook Entry
    db_cashbook = Cashbook(
        date=payment.date,
        type="Credit",
        amount=payment.amount,
        method=payment.method,
        note=f"Payment for Bill #{sale.id}",
        payment_id=db_payment.id
    )
    db.add(db_cashbook)
    
    db.commit()
    db.refresh(sale)
    db.commit()
    db.refresh(sale)
    return sale

@router.put("/{sale_id}", response_model=SaleSchema)
def update_sale(sale_id: int, sale_update: SaleCreate, db: Session = Depends(get_db)):
    db_sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not db_sale:
        raise HTTPException(status_code=404, detail="Sale not found")

    # 1. Update Basic Fields
    db_sale.customer_id = sale_update.customer_id
    db_sale.sale_date = sale_update.sale_date
    db_sale.recall_date = sale_update.recall_date
    db_sale.subtotal = sale_update.subtotal
    db_sale.discount_percent = sale_update.discount_percent
    db_sale.net_amount = sale_update.net_amount
    # received_amount stays as is unless we want to allow editing it (complex due to cashbook)
    # db_sale.received_amount = sale_update.received_amount 
    
    # Recalculate Due Amount based on new Net Amount and existing Received Amount
    db_sale.due_amount = db_sale.net_amount - (db_sale.received_amount or 0)
    
    # Update Status
    if db_sale.due_amount <= 0:
        db_sale.status = "Completed"
        db_sale.due_amount = 0
    else:
        db_sale.status = "Pending" # Reset to Pending if due amount increases

    # 2. Update Items (Delete all and recreate)
    # First, delete existing items
    db.query(SaleItem).filter(SaleItem.sale_id == sale_id).delete()
    
    # Add new items
    for item in sale_update.items:
        db_item = SaleItem(
            sale_id=sale_id,
            category=item.category,
            item_type=item.item_type,
            item_detail=item.item_detail,
            name=item.name,
            note=item.note,
            price=item.price,
            quantity=item.quantity,
            amount=item.amount
        )
        db.add(db_item)

    # Note: We are NOT touching payments/cashbook here. 
    # If the user wants to adjust payments, they should use the specific add_payment or future delete_payment features.

    db.commit()
    db.refresh(db_sale)
    return db_sale
