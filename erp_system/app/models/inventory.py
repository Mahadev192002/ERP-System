# ============================================================
# app/models/inventory.py - Inventory Management Models
# ============================================================
# These models represent the Inventory Management module tables.
# They track products, stock levels, warehouses, and suppliers.
#
# DATABASE RELATIONSHIPS:
# Category ──< Product >── Supplier (many-to-many via ProductSupplier)
# Warehouse ──< StockTransaction >── Product
# Product ──< StockTransaction

import enum
from sqlalchemy import (
    Column, String, Integer, Float, Text, Boolean,
    ForeignKey, Enum, Numeric, DateTime
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class ProductStatus(str, enum.Enum):
    """Product availability status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISCONTINUED = "discontinued"
    OUT_OF_STOCK = "out_of_stock"


class TransactionType(str, enum.Enum):
    """Types of stock movement transactions."""
    PURCHASE = "purchase"       # Stock received from supplier
    SALE = "sale"               # Stock sold to customer
    ADJUSTMENT = "adjustment"   # Manual adjustment (correction)
    TRANSFER = "transfer"       # Moved between warehouses
    RETURN = "return"           # Customer return
    DAMAGE = "damage"           # Damaged goods written off


# ============================================================
# CATEGORY MODEL
# ============================================================

class Category(BaseModel):
    """
    Product category model.
    
    Supports parent-child categories (hierarchical):
    Electronics → Computers → Laptops
    
    Database Table: categories
    """
    __tablename__ = "categories"
    
    name = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Category name (e.g., Electronics, Office Supplies)"
    )
    
    description = Column(Text, nullable=True)
    
    # Self-referential foreign key for subcategories
    # parent_id = None means it's a top-level category
    parent_id = Column(
        UUID(as_uuid=True),
        ForeignKey("categories.id"),
        nullable=True,
        comment="Parent category ID for hierarchical categories"
    )
    
    image_url = Column(String(500), nullable=True, comment="Category image")
    
    # Relationships
    products = relationship("Product", back_populates="category")
    subcategories = relationship("Category", backref="parent", remote_side="Category.id")


# ============================================================
# SUPPLIER MODEL
# ============================================================

class Supplier(BaseModel):
    """
    Supplier/vendor model - companies that provide products.
    
    Database Table: suppliers
    """
    __tablename__ = "suppliers"
    
    name = Column(String(200), nullable=False, index=True, comment="Supplier company name")
    code = Column(String(20), unique=True, nullable=False, comment="Internal supplier code")
    
    # Contact information
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    website = Column(String(255), nullable=True)
    
    # Address
    address_line1 = Column(String(255), nullable=True)
    address_line2 = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True, default="India")
    postal_code = Column(String(20), nullable=True)
    
    # Business details
    tax_id = Column(String(50), nullable=True, comment="GST/VAT/Tax ID number")
    payment_terms = Column(String(100), nullable=True, comment="e.g., Net 30, Net 60")
    rating = Column(Float, nullable=True, comment="Supplier performance rating (1-5)")
    
    # Relationships
    products = relationship("Product", back_populates="primary_supplier")
    stock_transactions = relationship("StockTransaction", back_populates="supplier")


# ============================================================
# WAREHOUSE MODEL
# ============================================================

class Warehouse(BaseModel):
    """
    Warehouse/location model - where products are physically stored.
    
    Database Table: warehouses
    """
    __tablename__ = "warehouses"
    
    name = Column(String(200), nullable=False, comment="Warehouse name (e.g., Main Warehouse, North Branch)")
    code = Column(String(20), unique=True, nullable=False, comment="Short warehouse code")
    
    # Location
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True, default="India")
    
    # Capacity
    capacity = Column(Float, nullable=True, comment="Total storage capacity in cubic meters")
    manager_name = Column(String(200), nullable=True, comment="Warehouse manager name")
    manager_email = Column(String(255), nullable=True)
    
    # Relationships
    stock_transactions = relationship("StockTransaction", back_populates="warehouse")
    product_stocks = relationship("ProductStock", back_populates="warehouse")


# ============================================================
# PRODUCT MODEL
# ============================================================

class Product(BaseModel):
    """
    Product model - items tracked in inventory.
    
    Database Table: products
    
    Relationships:
    - Product belongs to one Category
    - Product has one primary Supplier
    - Product has many StockTransactions
    - Product has stock levels in multiple Warehouses (via ProductStock)
    """
    __tablename__ = "products"
    
    # Basic info
    name = Column(String(300), nullable=False, index=True, comment="Product name")
    sku = Column(String(100), unique=True, nullable=False, index=True, comment="Stock Keeping Unit - unique product code")
    barcode = Column(String(100), unique=True, nullable=True, comment="Barcode/EAN number")
    description = Column(Text, nullable=True)
    
    # Classification
    category_id = Column(
        UUID(as_uuid=True),
        ForeignKey("categories.id"),
        nullable=True,
        index=True
    )
    
    primary_supplier_id = Column(
        UUID(as_uuid=True),
        ForeignKey("suppliers.id"),
        nullable=True,
        index=True
    )
    
    # Pricing (using Numeric for precise money calculations - never use Float for money!)
    cost_price = Column(Numeric(12, 2), nullable=True, comment="What we pay the supplier")
    selling_price = Column(Numeric(12, 2), nullable=False, comment="What we sell it for")
    tax_rate = Column(Numeric(5, 2), default=0, comment="Tax percentage (e.g., 18 for 18% GST)")
    
    # Physical properties
    weight = Column(Float, nullable=True, comment="Weight in kilograms")
    dimensions = Column(String(100), nullable=True, comment="L x W x H in cm")
    unit_of_measure = Column(String(50), default="piece", comment="e.g., piece, kg, liter, box")
    
    # Stock tracking
    current_stock = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Current total stock across all warehouses"
    )
    minimum_stock = Column(
        Integer,
        default=0,
        comment="Minimum stock level - trigger reorder alert below this"
    )
    reorder_quantity = Column(
        Integer,
        default=0,
        comment="How many units to order when restocking"
    )
    
    # Status
    status = Column(Enum(ProductStatus), default=ProductStatus.ACTIVE, nullable=False)
    
    # Images (JSON array of image URLs)
    images = Column(Text, nullable=True, comment="JSON array of image URLs")
    
    # Additional metadata
    notes = Column(Text, nullable=True)
    
    # Relationships
    category = relationship("Category", back_populates="products")
    primary_supplier = relationship("Supplier", back_populates="products")
    stock_transactions = relationship("StockTransaction", back_populates="product")
    warehouse_stocks = relationship("ProductStock", back_populates="product")
    order_items = relationship("OrderItem", back_populates="product")
    
    @property
    def is_low_stock(self) -> bool:
        """Check if this product needs to be reordered."""
        return self.current_stock <= self.minimum_stock
    
    @property
    def profit_margin(self) -> float:
        """Calculate profit margin percentage."""
        if self.cost_price and self.selling_price and self.cost_price > 0:
            return float((self.selling_price - self.cost_price) / self.cost_price * 100)
        return 0.0


# ============================================================
# PRODUCT STOCK MODEL (Stock by Warehouse)
# ============================================================

class ProductStock(BaseModel):
    """
    Tracks stock levels for each product in each warehouse.
    
    A product can be stored in multiple warehouses.
    This model tracks how many units are in each location.
    
    Database Table: product_stocks
    """
    __tablename__ = "product_stocks"
    
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False, index=True)
    warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id"), nullable=False, index=True)
    
    quantity = Column(Integer, default=0, nullable=False, comment="Current stock quantity")
    reserved_quantity = Column(Integer, default=0, comment="Quantity reserved for pending orders")
    location_code = Column(String(50), nullable=True, comment="Shelf/bin location within warehouse")
    
    # Relationships
    product = relationship("Product", back_populates="warehouse_stocks")
    warehouse = relationship("Warehouse", back_populates="product_stocks")
    
    @property
    def available_quantity(self) -> int:
        """Available = total - reserved"""
        return self.quantity - self.reserved_quantity


# ============================================================
# STOCK TRANSACTION MODEL
# ============================================================

class StockTransaction(BaseModel):
    """
    Records every movement of stock (in or out).
    
    This provides a complete audit trail of all inventory changes.
    Think of it like a bank statement for your inventory.
    
    Database Table: stock_transactions
    """
    __tablename__ = "stock_transactions"
    
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=False, index=True)
    warehouse_id = Column(UUID(as_uuid=True), ForeignKey("warehouses.id"), nullable=True, index=True)
    supplier_id = Column(UUID(as_uuid=True), ForeignKey("suppliers.id"), nullable=True)
    
    # Transaction details
    transaction_type = Column(Enum(TransactionType), nullable=False, index=True)
    quantity = Column(Integer, nullable=False, comment="Positive = stock in, Negative = stock out")
    unit_cost = Column(Numeric(12, 2), nullable=True, comment="Cost per unit at time of transaction")
    
    # Reference to related document
    reference_id = Column(String(36), nullable=True, comment="Related Order ID, Purchase Order ID, etc.")
    reference_type = Column(String(50), nullable=True, comment="Type of reference document")
    
    # Stock levels at time of transaction (for audit trail)
    stock_before = Column(Integer, nullable=True, comment="Stock level before this transaction")
    stock_after = Column(Integer, nullable=True, comment="Stock level after this transaction")
    
    notes = Column(Text, nullable=True)
    
    # Relationships
    product = relationship("Product", back_populates="stock_transactions")
    warehouse = relationship("Warehouse", back_populates="stock_transactions")
    supplier = relationship("Supplier", back_populates="stock_transactions")
