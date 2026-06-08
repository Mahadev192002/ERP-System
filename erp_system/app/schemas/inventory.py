# app/schemas/inventory.py - Inventory Pydantic Schemas
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from decimal import Decimal
from app.models.inventory import ProductStatus, TransactionType


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ============================================================
# CATEGORY SCHEMAS
# ============================================================

class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, example="Electronics")
    description: Optional[str] = None
    parent_id: Optional[UUID] = None
    image_url: Optional[str] = None


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    parent_id: Optional[UUID] = None
    image_url: Optional[str] = None


class CategoryResponse(BaseSchema):
    id: UUID
    name: str
    description: Optional[str] = None
    parent_id: Optional[UUID] = None
    image_url: Optional[str] = None
    is_active: bool
    created_at: datetime


# ============================================================
# SUPPLIER SCHEMAS
# ============================================================

class SupplierCreate(BaseModel):
    name: str = Field(..., example="ABC Suppliers Pvt Ltd")
    code: str = Field(..., min_length=2, max_length=20, example="SUP001")
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address_line1: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: str = "India"
    postal_code: Optional[str] = None
    tax_id: Optional[str] = Field(None, description="GST/VAT number")
    payment_terms: Optional[str] = Field(None, example="Net 30")
    rating: Optional[float] = Field(None, ge=1, le=5)


class SupplierResponse(BaseSchema):
    id: UUID
    name: str
    code: str
    email: Optional[str] = None
    phone: Optional[str] = None
    city: Optional[str] = None
    country: str
    tax_id: Optional[str] = None
    payment_terms: Optional[str] = None
    rating: Optional[float] = None
    is_active: bool
    created_at: datetime


# ============================================================
# WAREHOUSE SCHEMAS
# ============================================================

class WarehouseCreate(BaseModel):
    name: str = Field(..., example="Main Warehouse")
    code: str = Field(..., min_length=2, max_length=20, example="WH001")
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: str = "India"
    capacity: Optional[float] = None
    manager_name: Optional[str] = None
    manager_email: Optional[str] = None


class WarehouseResponse(BaseSchema):
    id: UUID
    name: str
    code: str
    city: Optional[str] = None
    state: Optional[str] = None
    country: str
    capacity: Optional[float] = None
    manager_name: Optional[str] = None
    is_active: bool
    created_at: datetime


# ============================================================
# PRODUCT SCHEMAS
# ============================================================

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=300, example="Laptop Dell Inspiron 15")
    sku: str = Field(..., min_length=2, max_length=100, example="LAP-DELL-001")
    barcode: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[UUID] = None
    primary_supplier_id: Optional[UUID] = None
    cost_price: Optional[Decimal] = Field(None, ge=0, example=45000.00)
    selling_price: Decimal = Field(..., ge=0, example=55000.00)
    tax_rate: Decimal = Field(default=18, ge=0, le=100, example=18)
    weight: Optional[float] = None
    unit_of_measure: str = Field(default="piece", example="piece")
    minimum_stock: int = Field(default=5, ge=0)
    reorder_quantity: int = Field(default=10, ge=0)


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[UUID] = None
    primary_supplier_id: Optional[UUID] = None
    cost_price: Optional[Decimal] = None
    selling_price: Optional[Decimal] = None
    tax_rate: Optional[Decimal] = None
    minimum_stock: Optional[int] = None
    reorder_quantity: Optional[int] = None
    status: Optional[ProductStatus] = None


class ProductResponse(BaseSchema):
    id: UUID
    name: str
    sku: str
    barcode: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[UUID] = None
    primary_supplier_id: Optional[UUID] = None
    cost_price: Optional[Decimal] = None
    selling_price: Decimal
    tax_rate: Decimal
    unit_of_measure: str
    current_stock: int
    minimum_stock: int
    reorder_quantity: int
    status: ProductStatus
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ProductListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[ProductResponse]


# ============================================================
# STOCK TRANSACTION SCHEMAS
# ============================================================

class StockTransactionCreate(BaseModel):
    product_id: UUID
    warehouse_id: Optional[UUID] = None
    supplier_id: Optional[UUID] = None
    transaction_type: TransactionType
    quantity: int = Field(..., description="Positive for stock in, negative for stock out")
    unit_cost: Optional[Decimal] = None
    reference_id: Optional[str] = None
    reference_type: Optional[str] = None
    notes: Optional[str] = None


class StockTransactionResponse(BaseSchema):
    id: UUID
    product_id: UUID
    warehouse_id: Optional[UUID] = None
    transaction_type: TransactionType
    quantity: int
    unit_cost: Optional[Decimal] = None
    stock_before: Optional[int] = None
    stock_after: Optional[int] = None
    notes: Optional[str] = None
    created_at: datetime


# Low Stock Alert Response
class LowStockAlert(BaseModel):
    product_id: UUID
    product_name: str
    sku: str
    current_stock: int
    minimum_stock: int
    reorder_quantity: int
    primary_supplier: Optional[str] = None
