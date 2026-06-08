# ============================================================
# app/models/finance.py - Finance & Accounting Models
# ============================================================
# These models handle financial operations:
# - Expense tracking (money going out)
# - Revenue tracking (money coming in)
# - Invoice generation
# - Transaction records

import enum
from sqlalchemy import Column, String, Integer, Text, ForeignKey, Enum, Numeric, DateTime, Date, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class ExpenseStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"


class InvoiceStatus(str, enum.Enum):
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class TransactionType(str, enum.Enum):
    CREDIT = "credit"   # Money in
    DEBIT = "debit"     # Money out


class PaymentMethod(str, enum.Enum):
    CASH = "cash"
    BANK_TRANSFER = "bank_transfer"
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    UPI = "upi"
    CHEQUE = "cheque"
    ONLINE = "online"


# ============================================================
# EXPENSE MODEL
# ============================================================

class Expense(BaseModel):
    """
    Business expense tracking model.
    
    Tracks money spent by employees or the company.
    Expenses require approval before reimbursement.
    
    Database Table: expenses
    """
    __tablename__ = "expenses"
    
    # Who submitted this expense
    submitted_by_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    
    # Expense details
    title = Column(String(300), nullable=False, comment="Brief expense description")
    description = Column(Text, nullable=True)
    
    category = Column(
        String(100),
        nullable=False,
        comment="Expense category (Travel, Meals, Equipment, etc.)"
    )
    
    amount = Column(Numeric(12, 2), nullable=False, comment="Expense amount in local currency")
    currency = Column(String(3), default="INR", comment="Currency code (INR, USD, etc.)")
    
    expense_date = Column(Date, nullable=False, comment="When was this expense incurred?")
    
    # Approval workflow
    status = Column(Enum(ExpenseStatus), default=ExpenseStatus.PENDING, nullable=False)
    approved_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    rejection_reason = Column(Text, nullable=True)
    
    # Receipt/supporting document
    receipt_url = Column(String(500), nullable=True, comment="URL to uploaded receipt image")
    
    # Payment details (after approval)
    is_reimbursed = Column(Boolean, default=False)
    reimbursed_date = Column(DateTime(timezone=True), nullable=True)
    payment_method = Column(Enum(PaymentMethod), nullable=True)
    
    # Department/project allocation
    department_id = Column(UUID(as_uuid=True), ForeignKey("departments.id"), nullable=True)
    project_code = Column(String(50), nullable=True)
    
    # Relationships
    submitted_by = relationship("User", foreign_keys=[submitted_by_id])
    approved_by = relationship("User", foreign_keys=[approved_by_id])
    department = relationship("Department")


# ============================================================
# REVENUE MODEL
# ============================================================

class Revenue(BaseModel):
    """
    Revenue tracking model - records of money coming into the business.
    
    Can be linked to Orders or tracked manually.
    
    Database Table: revenues
    """
    __tablename__ = "revenues"
    
    title = Column(String(300), nullable=False)
    description = Column(Text, nullable=True)
    
    amount = Column(Numeric(12, 2), nullable=False, comment="Revenue amount")
    currency = Column(String(3), default="INR")
    
    revenue_date = Column(Date, nullable=False)
    
    # Revenue category
    category = Column(
        String(100),
        nullable=False,
        comment="Revenue source type (Product Sales, Services, Subscription, etc.)"
    )
    
    # Link to order if this came from a sale
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=True)
    
    payment_method = Column(Enum(PaymentMethod), nullable=True)
    payment_reference = Column(String(100), nullable=True, comment="Bank/payment reference")
    
    # Relationships
    order = relationship("Order")
    customer = relationship("Customer")


# ============================================================
# INVOICE MODEL
# ============================================================

class Invoice(BaseModel):
    """
    Invoice model - formal payment requests sent to customers.
    
    An invoice is generated after a sale and tracks payment status.
    
    Database Table: invoices
    """
    __tablename__ = "invoices"
    
    # Unique invoice number (e.g., INV-2024-0001)
    invoice_number = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="Unique invoice number"
    )
    
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=False, index=True)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    
    # Dates
    invoice_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False, comment="Payment due date")
    
    # Amounts
    subtotal = Column(Numeric(12, 2), nullable=False, comment="Before tax")
    tax_amount = Column(Numeric(12, 2), default=0, comment="Tax charged")
    discount_amount = Column(Numeric(12, 2), default=0, comment="Discount given")
    total_amount = Column(Numeric(12, 2), nullable=False, comment="Final amount due")
    paid_amount = Column(Numeric(12, 2), default=0, comment="Amount already paid")
    
    currency = Column(String(3), default="INR")
    
    status = Column(Enum(InvoiceStatus), default=InvoiceStatus.DRAFT, nullable=False)
    
    # Invoice content (line items stored as JSON)
    line_items = Column(Text, nullable=True, comment="JSON array of invoice line items")
    
    notes = Column(Text, nullable=True, comment="Notes shown on the invoice")
    terms = Column(Text, nullable=True, comment="Payment terms and conditions")
    
    # PDF of generated invoice
    pdf_url = Column(String(500), nullable=True, comment="URL to generated PDF invoice")
    
    # Relationships
    customer = relationship("Customer")
    order = relationship("Order")
    transactions = relationship("FinanceTransaction", back_populates="invoice")
    
    @property
    def balance_due(self):
        return float(self.total_amount) - float(self.paid_amount)
    
    @property
    def is_overdue(self) -> bool:
        from datetime import date
        return self.due_date < date.today() and self.status != InvoiceStatus.PAID


# ============================================================
# FINANCE TRANSACTION MODEL
# ============================================================

class FinanceTransaction(BaseModel):
    """
    Financial transaction record - every money movement.
    
    This is the general ledger of the ERP system.
    Every payment, receipt, and transfer creates a transaction record.
    
    Database Table: finance_transactions
    """
    __tablename__ = "finance_transactions"
    
    # Transaction identification
    transaction_number = Column(String(50), unique=True, nullable=False, index=True)
    
    transaction_type = Column(Enum(TransactionType), nullable=False, index=True)
    
    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(3), default="INR")
    
    transaction_date = Column(DateTime(timezone=True), nullable=False)
    
    description = Column(Text, nullable=True)
    
    # What this transaction is for
    category = Column(String(100), nullable=True, comment="Transaction category")
    
    # Links to related records
    invoice_id = Column(UUID(as_uuid=True), ForeignKey("invoices.id"), nullable=True)
    expense_id = Column(UUID(as_uuid=True), ForeignKey("expenses.id"), nullable=True)
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    
    # Bank/payment details
    payment_method = Column(Enum(PaymentMethod), nullable=True)
    payment_reference = Column(String(100), nullable=True, comment="Bank reference / UTR number")
    
    # Account details
    account_name = Column(String(200), nullable=True, comment="Bank account or budget account")
    
    # Relationships
    invoice = relationship("Invoice", back_populates="transactions")
