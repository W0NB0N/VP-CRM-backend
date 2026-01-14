from datetime import date
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from decimal import Decimal

# --- Customer Schemas ---
class PrescriptionBase(BaseModel):
    date: date
    type: Optional[str] = None
    doctor_name: Optional[str] = None
    right_eye: Optional[Dict[str, Any]] = None
    left_eye: Optional[Dict[str, Any]] = None
    pd: Optional[str] = None
    psm: Optional[str] = None
    fh: Optional[str] = None

class PrescriptionCreate(PrescriptionBase):
    pass

class Prescription(PrescriptionBase):
    id: int
    customer_id: int
    
    class Config:
        from_attributes = True

class CustomerBase(BaseModel):
    name: str
    phone: str
    gender: Optional[str] = None
    dob: Optional[date] = None
    age: Optional[int] = None
    notes: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class Customer(CustomerBase):
    id: int
    prescriptions: List[Prescription] = []
    
    class Config:
        from_attributes = True

# --- Sale Schemas ---
class SaleItemBase(BaseModel):
    category: str
    item_type: Optional[str] = None
    item_detail: Optional[str] = None
    name: str
    note: Optional[str] = None
    price: Decimal
    quantity: int = 1
    amount: Decimal

class SaleItemCreate(SaleItemBase):
    pass

class SaleItem(SaleItemBase):
    id: int
    sale_id: int
    
    class Config:
        from_attributes = True

class PaymentBase(BaseModel):
    amount: Decimal
    method: str
    date: date

class PaymentCreate(PaymentBase):
    pass

class Payment(PaymentBase):
    id: int
    sale_id: int
    
    class Config:
        from_attributes = True

class SaleBase(BaseModel):
    customer_id: int
    prescription_id: Optional[int] = None
    sale_date: date
    recall_date: Optional[date] = None
    subtotal: Decimal
    discount_percent: Decimal = 0
    net_amount: Decimal
    received_amount: Decimal = 0
    due_amount: Decimal = 0
    status: str = "Pending"

class SaleCreate(SaleBase):
    items: List[SaleItemCreate]
    payments: List[PaymentCreate] = []

class Sale(SaleBase):
    id: int
    items: List[SaleItem]
    payments: List[Payment]
    customer: Customer
    
    class Config:
        from_attributes = True

# --- Cashbook Schemas ---
class CashbookBase(BaseModel):
    date: date
    type: str
    amount: Decimal
    method: Optional[str] = None
    note: Optional[str] = None
    payment_id: Optional[int] = None

class CashbookCreate(CashbookBase):
    pass

class Cashbook(CashbookBase):
    id: int
    
    class Config:
        from_attributes = True

class DashboardStats(BaseModel):
    todays_sales: object # amount, count
    this_month_sales: object # amount, count
    last_month_sales: object # amount, count
    total_due: Decimal
    recent_sales: List[Sale]
    recalls_today: List[Customer]
    birthdays_today: List[Customer]

# --- Settings Schemas ---
class SettingBase(BaseModel):
    key: str
    value: Optional[str] = None

class SettingCreate(SettingBase):
    pass

class Setting(SettingBase):
    class Config:
        from_attributes = True

# --- Auth Schemas ---
class ChangePassword(BaseModel):
    current_password: str
    new_password: str

