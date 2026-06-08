# app/api/v1/endpoints/inventory.py - Inventory API Routes
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.db.database import get_db
from app.services.inventory_service import InventoryService
from app.schemas.inventory import (
    ProductCreate, ProductUpdate, ProductResponse, ProductListResponse,
    CategoryCreate, CategoryResponse, SupplierCreate, SupplierResponse,
    WarehouseCreate, WarehouseResponse, StockTransactionCreate, StockTransactionResponse,
    LowStockAlert
)
from app.schemas.user import MessageResponse
from app.core.dependencies import get_current_user, get_manager_or_above
from app.models.user import User
from typing import List

router = APIRouter(prefix="/inventory", tags=["📦 Inventory"])

# ---- PRODUCTS ----
@router.get("/products", response_model=ProductListResponse, summary="List products")
async def list_products(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    category_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    low_stock_only: bool = Query(False),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all products with filtering, searching, sorting and pagination."""
    service = InventoryService(db)
    return await service.get_products(page, page_size, search, category_id, status, low_stock_only, sort_by, sort_order)


@router.post("/products", response_model=ProductResponse, status_code=201, summary="Create product")
async def create_product(
    data: ProductCreate,
    current_user: User = Depends(get_manager_or_above),
    db: AsyncSession = Depends(get_db)
):
    """Create a new product. Manager or above required."""
    service = InventoryService(db)
    product = await service.create_product(data, str(current_user.id))
    await db.commit()
    await db.refresh(product)
    return product


@router.get("/products/low-stock", response_model=List[ProductResponse], summary="Get low stock products")
async def get_low_stock(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all products below minimum stock level (reorder alert)."""
    service = InventoryService(db)
    return await service.get_low_stock_products()


@router.get("/products/{product_id}", response_model=ProductResponse, summary="Get product")
async def get_product(
    product_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    return await service.get_product(product_id)


@router.put("/products/{product_id}", response_model=ProductResponse, summary="Update product")
async def update_product(
    product_id: str,
    data: ProductUpdate,
    current_user: User = Depends(get_manager_or_above),
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    product = await service.update_product(product_id, data, str(current_user.id))
    await db.commit()
    await db.refresh(product)
    return product


@router.delete("/products/{product_id}", response_model=MessageResponse, summary="Delete product")
async def delete_product(
    product_id: str,
    current_user: User = Depends(get_manager_or_above),
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    await service.delete_product(product_id, str(current_user.id))
    await db.commit()
    return {"message": "Product deleted successfully", "success": True}


# ---- STOCK TRANSACTIONS ----
@router.post("/stock-transactions", response_model=StockTransactionResponse, status_code=201,
             summary="Record stock movement")
async def record_transaction(
    data: StockTransactionCreate,
    current_user: User = Depends(get_manager_or_above),
    db: AsyncSession = Depends(get_db)
):
    """Record stock in/out movement. Updates product stock levels automatically."""
    service = InventoryService(db)
    txn = await service.record_stock_transaction(data, str(current_user.id))
    await db.commit()
    await db.refresh(txn)
    return txn


# ---- CATEGORIES ----
@router.get("/categories", response_model=List[CategoryResponse], summary="List categories")
async def list_categories(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    return await service.get_categories()


@router.post("/categories", response_model=CategoryResponse, status_code=201, summary="Create category")
async def create_category(
    data: CategoryCreate,
    current_user: User = Depends(get_manager_or_above),
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    cat = await service.create_category(data, str(current_user.id))
    await db.commit()
    await db.refresh(cat)
    return cat


# ---- SUPPLIERS ----
@router.get("/suppliers", response_model=List[SupplierResponse], summary="List suppliers")
async def list_suppliers(
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    return await service.get_suppliers(search)


@router.post("/suppliers", response_model=SupplierResponse, status_code=201, summary="Create supplier")
async def create_supplier(
    data: SupplierCreate,
    current_user: User = Depends(get_manager_or_above),
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    supplier = await service.create_supplier(data, str(current_user.id))
    await db.commit()
    await db.refresh(supplier)
    return supplier


# ---- WAREHOUSES ----
@router.get("/warehouses", response_model=List[WarehouseResponse], summary="List warehouses")
async def list_warehouses(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    return await service.get_warehouses()


@router.post("/warehouses", response_model=WarehouseResponse, status_code=201, summary="Create warehouse")
async def create_warehouse(
    data: WarehouseCreate,
    current_user: User = Depends(get_manager_or_above),
    db: AsyncSession = Depends(get_db)
):
    service = InventoryService(db)
    wh = await service.create_warehouse(data, str(current_user.id))
    await db.commit()
    await db.refresh(wh)
    return wh
