# app/api/v1/endpoints/orders.py - Orders API Routes
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.db.database import get_db
from app.services.orders_service import OrdersService
from app.schemas.finance import CustomerCreate, CustomerResponse, OrderCreate, OrderStatusUpdate, PaymentCreate, PaymentResponse, OrderResponse
from app.core.dependencies import get_current_user, get_manager_or_above
from app.models.user import User

router = APIRouter(prefix="/orders", tags=["🛒 Orders"])

@router.get("/customers", summary="List customers")
async def list_customers(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    return await OrdersService(db).get_customers(page, page_size, search)

@router.post("/customers", response_model=CustomerResponse, status_code=201)
async def create_customer(data: CustomerCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = OrdersService(db)
    customer = await svc.create_customer(data, str(current_user.id))
    await db.commit(); await db.refresh(customer)
    return customer

@router.get("/", summary="List orders")
async def list_orders(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None, customer_id: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    return await OrdersService(db).get_orders(page, page_size, status, customer_id, search)

@router.post("/", response_model=OrderResponse, status_code=201, summary="Create order")
async def create_order(data: OrderCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Create a new order. Automatically deducts stock and calculates totals."""
    svc = OrdersService(db)
    order = await svc.create_order(data, str(current_user.id))
    await db.commit()
    return order

@router.put("/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: str, data: OrderStatusUpdate,
    current_user: User = Depends(get_manager_or_above), db: AsyncSession = Depends(get_db)
):
    svc = OrdersService(db)
    order = await svc.update_order_status(order_id, data, str(current_user.id))
    await db.commit()
    return order

@router.post("/payments", response_model=PaymentResponse, status_code=201, summary="Record payment")
async def record_payment(data: PaymentCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = OrdersService(db)
    payment = await svc.record_payment(data, str(current_user.id))
    await db.commit(); await db.refresh(payment)
    return payment

@router.get("/stats/overview", summary="Order statistics")
async def order_stats(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await OrdersService(db).get_order_stats()
