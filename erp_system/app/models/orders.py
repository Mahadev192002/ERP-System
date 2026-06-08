# ============================================================
# app/models/orders.py - Order Processing Models
# ============================================================
# These models handle the complete order lifecycle:
# Customer → Order → Order Items → Payment

import enum
from sqlalchemy import Column, String, Integer, Text, ForeignKey, Enum, Numeric, DateTime, Date, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class OrderStatus(str, enum.Enum):
    """Order lifecycle status."""
    PENDING = "pending"           # Just created, not confirmed
    CONFIRMED = "confirmed"       # Payment confirmed, processing
    PROCESSING = "processing"     # Being packed/prepared
    SHIPPED = "shipped"           # Sent to customer
    DELIVERED = "delivered"       # Customer received it
    CANCELLED = "cancelled"       # Order was cancelled
    RETURNED = "returned"         # Customer returned it
    REFUNDED = "refunded"         # Money was returned to customer


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    PARTIAL = "partial"
    PAID = "paid"
    REFUNDED = "refunded"
    FAILED = "failed"


class CustomerType(str, enum.Enum):
    INDIVIDUAL = "individual"
    BUSINESS = "business"


# ============================================================
# CUSTOMER MODEL
# ============================================================

class Customer(BaseModel):
    """
    Customer model - people or companies that buy from us.
    
    Note: Customers are different from Users (Users are internal staff).
    Customers are the people we sell to.
    
    Database Table: customers
    """
    __tablename__ = "customers"
    
    customer_code = Column(String(20), unique=True, nullable=False, index=True, comment="Internal customer code (e.g., CUST001)")
    
    customer_type = Column(Enum(CustomerType), default=CustomerType.INDIVIDUAL)
    
    # Individual customer
    first_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=True)
    
    # Business customer
    company_name = Column(String(200), nullable=True)
    gst_number = Column(String(20), nullable=True, comment="GST registration number")
    
    # Contact
    email = Column(String(255), nullable=True, unique=True, index=True)
    phone = Column(String(20), nullable=True)
    
    # Billing address
    billing_address = Column(Text, nullable=True)
    billing_city = Column(String(100), nullable=True)
    billing_state = Column(String(100), nullable=True)
    billing_country = Column(String(100), nullable=True, default="India")
    billing_postal_code = Column(String(20), nullable=True)
    
    # Shipping address (if different from billing)
    shipping_address = Column(Text, nullable=True)
    shipping_city = Column(String(100), nullable=True)
    shipping_state = Column(String(100), nullable=True)
    shipping_country = Column(String(100), nullable=True)
    shipping_postal_code = Column(String(20), nullable=True)
    
    # Credit terms
    credit_limit = Column(Numeric(12, 2), default=0, comment="Maximum credit allowed")
    outstanding_balance = Column(Numeric(12, 2), default=0, comment="Current outstanding amount")
    
    notes = Column(Text, nullable=True)
    
    # Relationships
    orders = relationship("Order", back_populates="customer")
    
    @property
    def display_name(self) -> str:
        if self.customer_type == CustomerType.BUSINESS:
            return self.company_name or "Unknown Business"
        return f"{self.first_name or ''} {self.last_name or ''}".strip()


# ============================================================
# ORDER MODEL
# ============================================================

class Order(BaseModel):
    """
    Sales order model - represents a customer purchase.
    
    An order contains:
    - Who ordered (Customer)
    - What they ordered (OrderItems)
    - How much it costs (amounts)
    - Payment status
    - Shipping status
    
    Database Table: orders
    """
    __tablename__ = "orders"
    
    # Unique order number shown to customers (e.g., ORD-2024-00001)
    order_number = Column(String(50), unique=True, nullable=False, index=True)
    
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=False, index=True)
    
    # Who took/processed this order
    processed_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Order status tracking
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING, nullable=False, index=True)
    
    # Important dates
    order_date = Column(DateTime(timezone=True), nullable=False, comment="When order was placed")
    expected_delivery_date = Column(Date, nullable=True)
    actual_delivery_date = Column(Date, nullable=True)
    
    # Amounts
    subtotal = Column(Numeric(12, 2), nullable=False, comment="Sum of all item prices before tax")
    tax_amount = Column(Numeric(12, 2), default=0, comment="Total tax charged")
    shipping_amount = Column(Numeric(12, 2), default=0, comment="Shipping cost")
    discount_amount = Column(Numeric(12, 2), default=0, comment="Discount given")
    total_amount = Column(Numeric(12, 2), nullable=False, comment="Grand total")
    
    currency = Column(String(3), default="INR")
    
    # Payment
    payment_status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)
    
    # Shipping details
    shipping_address = Column(Text, nullable=True)
    tracking_number = Column(String(100), nullable=True, comment="Courier tracking number")
    shipping_provider = Column(String(100), nullable=True, comment="FedEx, DHL, Blue Dart, etc.")
    
    # Additional info
    notes = Column(Text, nullable=True, comment="Internal notes")
    customer_notes = Column(Text, nullable=True, comment="Customer's special instructions")
    
    # Relationships
    customer = relationship("Customer", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="order")
    processed_by = relationship("User")
    
    @property
    def item_count(self) -> int:
        return len(self.order_items)


# ============================================================
# ORDER ITEM MODEL
# ============================================================

class OrderItem(BaseModel):
    """
    Individual line items within an order.
    
    Each order can have multiple products.
    Example Order:
    - 3x Widget A @ ₹100 = ₹300
    - 2x Widget B @ ₹250 = ₹500
    Total: ₹800
    
    Database Table: order_items
    """
    __tablename__ = "order_items"
    
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False, index=True)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False, index=True)
    
    quantity = Column(Integer, nullable=False, comment="Number of units ordered")
    unit_price = Column(Numeric(12, 2), nullable=False, comment="Price per unit at time of order")
    tax_rate = Column(Numeric(5, 2), default=0, comment="Tax rate applied")
    tax_amount = Column(Numeric(12, 2), default=0)
    discount_percent = Column(Numeric(5, 2), default=0, comment="Discount percentage for this item")
    discount_amount = Column(Numeric(12, 2), default=0)
    
    # Calculated total for this line item
    total_price = Column(Numeric(12, 2), nullable=False, comment="quantity × unit_price after discount + tax")
    
    notes = Column(Text, nullable=True)
    
    # Relationships
    order = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")


# ============================================================
# PAYMENT MODEL
# ============================================================

class Payment(BaseModel):
    """
    Payment record for orders.
    
    An order can have multiple partial payments.
    Example: 50% advance + 50% on delivery.
    
    Database Table: payments
    """
    __tablename__ = "payments"
    
    order_id = Column(UUID(as_uuid=True), ForeignKey("orders.id"), nullable=False, index=True)
    
    # Payment identification
    payment_number = Column(String(50), unique=True, nullable=False, index=True)
    
    amount = Column(Numeric(12, 2), nullable=False, comment="Amount paid in this transaction")
    currency = Column(String(3), default="INR")
    
    payment_date = Column(DateTime(timezone=True), nullable=False)
    
    # How was it paid?
    payment_method = Column(String(50), nullable=False, comment="Cash, UPI, Bank Transfer, etc.")
    
    # Transaction reference from payment gateway or bank
    payment_reference = Column(String(200), nullable=True, comment="UTR, transaction ID, etc.")
    
    status = Column(
        String(20),
        default="success",
        comment="success, failed, pending, refunded"
    )
    
    notes = Column(Text, nullable=True)
    
    # Who received/processed this payment?
    received_by_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    
    # Relationships
    order = relationship("Order", back_populates="payments")
    received_by = relationship("User")
