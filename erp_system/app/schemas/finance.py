# app/schemas/finance.py - Finance Pydantic Schemas
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, date
from uuid import UUID
from decimal import Decimal
from app.models.finance import ExpenseStatus, InvoiceStatus, PaymentMethod


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ExpenseCreate(BaseModel):
    title: str = Field(..., example="Team lunch - Client meeting")
    description: Optional[str] = None
    category: str = Field(..., example="Meals & Entertainment")
    amount: Decimal = Field(..., gt=0, example=2500.00)
    currency: str = Field(default="INR")
    expense_date: date
    receipt_url: Optional[str] = None
    department_id: Optional[UUID] = None
    project_code: Optional[str] = None


class ExpenseResponse(BaseSchema):
    id: UUID
    title: str
    category: str
    amount: Decimal
    currency: str
    expense_date: date
    status: ExpenseStatus
    is_reimbursed: bool
    receipt_url: Optional[str] = None
    submitted_by_id: UUID
    created_at: datetime


class InvoiceCreate(BaseModel):
    customer_id: UUID
    order_id: Optional[UUID] = None
    invoice_date: date
    due_date: date
    subtotal: Decimal = Field(..., ge=0)
    tax_amount: Decimal = Field(default=0, ge=0)
    discount_amount: Decimal = Field(default=0, ge=0)
    total_amount: Decimal = Field(..., ge=0)
    currency: str = Field(default="INR")
    line_items: Optional[str] = Field(None, description="JSON array of line items")
    notes: Optional[str] = None
    terms: Optional[str] = None


class InvoiceResponse(BaseSchema):
    id: UUID
    invoice_number: str
    customer_id: UUID
    invoice_date: date
    due_date: date
    subtotal: Decimal
    tax_amount: Decimal
    total_amount: Decimal
    paid_amount: Decimal
    status: InvoiceStatus
    currency: str
    pdf_url: Optional[str] = None
    created_at: datetime


class RevenueCreate(BaseModel):
    title: str
    category: str = Field(..., example="Product Sales")
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(default="INR")
    revenue_date: date
    order_id: Optional[UUID] = None
    customer_id: Optional[UUID] = None
    payment_method: Optional[PaymentMethod] = None
    payment_reference: Optional[str] = None


class RevenueResponse(BaseSchema):
    id: UUID
    title: str
    category: str
    amount: Decimal
    currency: str
    revenue_date: date
    payment_method: Optional[PaymentMethod] = None
    created_at: datetime


# ============================================================
# app/schemas/orders.py content (merged here for brevity)
# ============================================================
from app.models.orders import OrderStatus, PaymentStatus, CustomerType


class CustomerCreate(BaseModel):
    customer_type: CustomerType = CustomerType.INDIVIDUAL
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    billing_address: Optional[str] = None
    billing_city: Optional[str] = None
    billing_state: Optional[str] = None
    billing_country: str = "India"
    gst_number: Optional[str] = None
    credit_limit: Decimal = Field(default=0, ge=0)


class CustomerResponse(BaseSchema):
    id: UUID
    customer_code: str
    customer_type: CustomerType
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    company_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    billing_city: Optional[str] = None
    credit_limit: Decimal
    outstanding_balance: Decimal
    is_active: bool
    created_at: datetime


class OrderItemCreate(BaseModel):
    product_id: UUID
    quantity: int = Field(..., ge=1)
    unit_price: Decimal = Field(..., ge=0)
    discount_percent: Decimal = Field(default=0, ge=0, le=100)
    notes: Optional[str] = None


class OrderCreate(BaseModel):
    customer_id: UUID
    order_items: List[OrderItemCreate] = Field(..., min_items=1)
    shipping_address: Optional[str] = None
    expected_delivery_date: Optional[date] = None
    notes: Optional[str] = None
    customer_notes: Optional[str] = None


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
    notes: Optional[str] = None
    tracking_number: Optional[str] = None
    shipping_provider: Optional[str] = None


class OrderItemResponse(BaseSchema):
    id: UUID
    product_id: UUID
    quantity: int
    unit_price: Decimal
    tax_rate: Decimal
    discount_percent: Decimal
    total_price: Decimal


class OrderResponse(BaseSchema):
    id: UUID
    order_number: str
    customer_id: UUID
    status: OrderStatus
    payment_status: PaymentStatus
    order_date: datetime
    subtotal: Decimal
    tax_amount: Decimal
    shipping_amount: Decimal
    discount_amount: Decimal
    total_amount: Decimal
    currency: str
    tracking_number: Optional[str] = None
    order_items: List[OrderItemResponse] = []
    created_at: datetime


class PaymentCreate(BaseModel):
    order_id: UUID
    amount: Decimal = Field(..., gt=0)
    payment_method: str
    payment_reference: Optional[str] = None
    notes: Optional[str] = None


class PaymentResponse(BaseSchema):
    id: UUID
    order_id: UUID
    payment_number: str
    amount: Decimal
    payment_method: str
    payment_reference: Optional[str] = None
    status: str
    created_at: datetime
