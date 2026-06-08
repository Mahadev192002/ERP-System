# app/services/inventory_service.py - Inventory Business Logic
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status
from typing import Optional, List
import logging

from app.models.inventory import Product, Category, Supplier, Warehouse, StockTransaction, TransactionType, ProductStock
from app.schemas.inventory import (
    ProductCreate, ProductUpdate, CategoryCreate, SupplierCreate,
    WarehouseCreate, StockTransactionCreate
)

logger = logging.getLogger(__name__)


class InventoryService:
    """Inventory management business logic."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    # ============================================================
    # PRODUCT OPERATIONS
    # ============================================================
    
    async def create_product(self, product_data: ProductCreate, created_by: str) -> Product:
        """Create a new product in inventory."""
        # Check SKU uniqueness
        existing = await self.db.execute(
            select(Product).where(Product.sku == product_data.sku)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Product with SKU '{product_data.sku}' already exists"
            )
        
        product = Product(**product_data.model_dump(), created_by=created_by)
        self.db.add(product)
        await self.db.flush()
        
        logger.info(f"Product created: {product.name} (SKU: {product.sku})")
        return product
    
    async def get_products(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        category_id: Optional[str] = None,
        status: Optional[str] = None,
        low_stock_only: bool = False,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> dict:
        """
        Get paginated, filtered, and sorted product list.
        
        This demonstrates a production-grade query with:
        - Full-text search across name and SKU
        - Category filtering
        - Status filtering  
        - Low stock filtering
        - Flexible sorting
        - Pagination
        """
        query = select(Product).where(Product.is_active == True)
        count_query = select(func.count(Product.id)).where(Product.is_active == True)
        
        # --- Apply Filters ---
        
        # Search filter: match name OR SKU OR barcode
        if search:
            search_filter = or_(
                Product.name.ilike(f"%{search}%"),
                Product.sku.ilike(f"%{search}%"),
                Product.barcode.ilike(f"%{search}%")
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        # Category filter
        if category_id:
            query = query.where(Product.category_id == category_id)
            count_query = count_query.where(Product.category_id == category_id)
        
        # Status filter
        if status:
            query = query.where(Product.status == status)
            count_query = count_query.where(Product.status == status)
        
        # Low stock filter: current_stock <= minimum_stock
        if low_stock_only:
            query = query.where(Product.current_stock <= Product.minimum_stock)
            count_query = count_query.where(Product.current_stock <= Product.minimum_stock)
        
        # --- Sorting ---
        sort_column = getattr(Product, sort_by, Product.created_at)
        if sort_order == "asc":
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())
        
        # --- Pagination ---
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        
        # --- Execute queries ---
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        result = await self.db.execute(query)
        products = result.scalars().all()
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": products
        }
    
    async def get_product(self, product_id: str) -> Product:
        """Get a single product by ID."""
        result = await self.db.execute(
            select(Product).where(
                and_(Product.id == product_id, Product.is_active == True)
            )
        )
        product = result.scalar_one_or_none()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    
    async def update_product(self, product_id: str, update_data: ProductUpdate, updated_by: str) -> Product:
        """Update product details."""
        product = await self.get_product(product_id)
        
        # Only update fields that were provided (partial update)
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(product, field, value)
        
        product.updated_by = updated_by
        await self.db.flush()
        
        logger.info(f"Product updated: {product.sku}")
        return product
    
    async def delete_product(self, product_id: str, deleted_by: str) -> bool:
        """Soft delete a product (set is_active=False)."""
        product = await self.get_product(product_id)
        
        # Check if product has stock - warn but allow deletion
        if product.current_stock > 0:
            logger.warning(f"Deleting product {product.sku} with {product.current_stock} units in stock")
        
        product.is_active = False
        product.updated_by = deleted_by
        await self.db.flush()
        
        logger.info(f"Product soft-deleted: {product.sku}")
        return True
    
    # ============================================================
    # STOCK MANAGEMENT
    # ============================================================
    
    async def record_stock_transaction(
        self,
        transaction_data: StockTransactionCreate,
        created_by: str
    ) -> StockTransaction:
        """
        Record a stock movement and update product's current_stock.
        
        This is the CORE of inventory management.
        Every time stock changes, we:
        1. Record the transaction (audit trail)
        2. Update the product's current_stock total
        """
        # Get the product
        product = await self.get_product(str(transaction_data.product_id))
        
        # Record stock level before the change
        stock_before = product.current_stock
        stock_after = stock_before + transaction_data.quantity
        
        # Validate: can't go negative (unless it's an adjustment)
        if stock_after < 0 and transaction_data.transaction_type != TransactionType.ADJUSTMENT:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock. Available: {stock_before}, Requested: {abs(transaction_data.quantity)}"
            )
        
        # Create the transaction record
        transaction = StockTransaction(
            **transaction_data.model_dump(),
            stock_before=stock_before,
            stock_after=stock_after,
            created_by=created_by
        )
        self.db.add(transaction)
        
        # Update product's current_stock
        product.current_stock = stock_after
        product.updated_by = created_by
        
        await self.db.flush()
        
        # Check if product is now low on stock
        if product.is_low_stock:
            logger.warning(
                f"LOW STOCK ALERT: {product.name} (SKU: {product.sku}) "
                f"is at {product.current_stock} units (min: {product.minimum_stock})"
            )
        
        logger.info(
            f"Stock transaction: {product.sku} {transaction_data.transaction_type} "
            f"{transaction_data.quantity} units. New stock: {stock_after}"
        )
        
        return transaction
    
    async def get_low_stock_products(self) -> List[Product]:
        """Get all products that are below minimum stock level."""
        result = await self.db.execute(
            select(Product).where(
                and_(
                    Product.is_active == True,
                    Product.current_stock <= Product.minimum_stock
                )
            ).order_by(Product.current_stock.asc())
        )
        return result.scalars().all()
    
    # ============================================================
    # CATEGORY OPERATIONS
    # ============================================================
    
    async def create_category(self, data: CategoryCreate, created_by: str) -> Category:
        """Create a product category."""
        existing = await self.db.execute(
            select(Category).where(Category.name == data.name)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail=f"Category '{data.name}' already exists")
        
        category = Category(**data.model_dump(), created_by=created_by)
        self.db.add(category)
        await self.db.flush()
        return category
    
    async def get_categories(self) -> List[Category]:
        """Get all active categories."""
        result = await self.db.execute(
            select(Category).where(Category.is_active == True).order_by(Category.name)
        )
        return result.scalars().all()
    
    # ============================================================
    # SUPPLIER OPERATIONS
    # ============================================================
    
    async def create_supplier(self, data: SupplierCreate, created_by: str) -> Supplier:
        """Create a new supplier."""
        existing = await self.db.execute(
            select(Supplier).where(Supplier.code == data.code)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail=f"Supplier code '{data.code}' already exists")
        
        supplier = Supplier(**data.model_dump(), created_by=created_by)
        self.db.add(supplier)
        await self.db.flush()
        return supplier
    
    async def get_suppliers(self, search: Optional[str] = None) -> List[Supplier]:
        """Get all active suppliers with optional search."""
        query = select(Supplier).where(Supplier.is_active == True)
        if search:
            query = query.where(
                or_(Supplier.name.ilike(f"%{search}%"), Supplier.code.ilike(f"%{search}%"))
            )
        result = await self.db.execute(query.order_by(Supplier.name))
        return result.scalars().all()
    
    # ============================================================
    # WAREHOUSE OPERATIONS
    # ============================================================
    
    async def create_warehouse(self, data: WarehouseCreate, created_by: str) -> Warehouse:
        """Create a new warehouse."""
        existing = await self.db.execute(
            select(Warehouse).where(Warehouse.code == data.code)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail=f"Warehouse code '{data.code}' already exists")
        
        warehouse = Warehouse(**data.model_dump(), created_by=created_by)
        self.db.add(warehouse)
        await self.db.flush()
        return warehouse
    
    async def get_warehouses(self) -> List[Warehouse]:
        """Get all active warehouses."""
        result = await self.db.execute(
            select(Warehouse).where(Warehouse.is_active == True).order_by(Warehouse.name)
        )
        return result.scalars().all()
