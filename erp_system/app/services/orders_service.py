# app/services/orders_service.py - Order Processing Business Logic
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, extract
from fastapi import HTTPException, status
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
import logging, uuid

from app.models.orders import Customer, Order, OrderItem, Payment, OrderStatus, PaymentStatus
from app.models.inventory import Product
from app.schemas.finance import CustomerCreate, OrderCreate, OrderStatusUpdate, PaymentCreate

logger = logging.getLogger(__name__)


class OrdersService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_customer(self, data: CustomerCreate, created_by: str) -> Customer:
        count_result = await self.db.execute(select(func.count(Customer.id)))
        count = count_result.scalar() + 1
        customer_code = f"CUST{count:04d}"
        customer = Customer(**data.model_dump(), customer_code=customer_code, created_by=created_by)
        self.db.add(customer)
        await self.db.flush()
        return customer

    async def get_customers(self, page=1, page_size=20, search=None) -> dict:
        query = select(Customer).where(Customer.is_active == True)
        count_query = select(func.count(Customer.id)).where(Customer.is_active == True)
        if search:
            sf = or_(
                Customer.first_name.ilike(f"%{search}%"),
                Customer.last_name.ilike(f"%{search}%"),
                Customer.company_name.ilike(f"%{search}%"),
                Customer.email.ilike(f"%{search}%"),
                Customer.customer_code.ilike(f"%{search}%")
            )
            query = query.where(sf)
            count_query = count_query.where(sf)
        total = (await self.db.execute(count_query)).scalar()
        offset = (page - 1) * page_size
        result = await self.db.execute(query.offset(offset).limit(page_size).order_by(Customer.created_at.desc()))
        return {"total": total, "page": page, "page_size": page_size, "items": result.scalars().all()}

    async def create_order(self, data: OrderCreate, processed_by_id: str) -> Order:
        """Create order with items, update stock, calculate totals."""
        # Generate order number
        year = datetime.now().year
        count_result = await self.db.execute(
            select(func.count(Order.id)).where(extract("year", Order.order_date) == year)
        )
        count = count_result.scalar() + 1
        order_number = f"ORD-{year}-{count:05d}"

        subtotal = Decimal("0")
        tax_total = Decimal("0")
        order_items = []

        for item_data in data.order_items:
            # Fetch product
            prod_result = await self.db.execute(select(Product).where(Product.id == item_data.product_id))
            product = prod_result.scalar_one_or_none()
            if not product:
                raise HTTPException(status_code=404, detail=f"Product {item_data.product_id} not found")
            if product.current_stock < item_data.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for {product.name}. Available: {product.current_stock}"
                )
            discount_amt = item_data.unit_price * item_data.quantity * (item_data.discount_percent / 100)
            base_total = item_data.unit_price * item_data.quantity - discount_amt
            tax_amt = base_total * (product.tax_rate / 100)
            line_total = base_total + tax_amt
            subtotal += base_total
            tax_total += tax_amt
            order_items.append(OrderItem(
                product_id=item_data.product_id,
                quantity=item_data.quantity,
                unit_price=item_data.unit_price,
                tax_rate=product.tax_rate,
                tax_amount=tax_amt,
                discount_percent=item_data.discount_percent,
                discount_amount=discount_amt,
                total_price=line_total,
                notes=item_data.notes,
                created_by=processed_by_id
            ))
            # Reserve stock
            product.current_stock -= item_data.quantity

        order = Order(
            order_number=order_number,
            customer_id=data.customer_id,
            processed_by_id=processed_by_id,
            order_date=datetime.utcnow(),
            subtotal=subtotal,
            tax_amount=tax_total,
            shipping_amount=Decimal("0"),
            discount_amount=Decimal("0"),
            total_amount=subtotal + tax_total,
            shipping_address=data.shipping_address,
            expected_delivery_date=data.expected_delivery_date,
            notes=data.notes,
            customer_notes=data.customer_notes,
            created_by=processed_by_id
        )
        self.db.add(order)
        await self.db.flush()

        for item in order_items:
            item.order_id = order.id
            self.db.add(item)

        await self.db.flush()
        logger.info(f"Order created: {order_number} total: {order.total_amount}")
        return order

    async def get_orders(self, page=1, page_size=20, status=None, customer_id=None, search=None) -> dict:
        query = select(Order).where(Order.is_active == True)
        count_query = select(func.count(Order.id)).where(Order.is_active == True)
        if status:
            query = query.where(Order.status == status)
            count_query = count_query.where(Order.status == status)
        if customer_id:
            query = query.where(Order.customer_id == customer_id)
            count_query = count_query.where(Order.customer_id == customer_id)
        if search:
            query = query.where(Order.order_number.ilike(f"%{search}%"))
            count_query = count_query.where(Order.order_number.ilike(f"%{search}%"))
        total = (await self.db.execute(count_query)).scalar()
        offset = (page - 1) * page_size
        result = await self.db.execute(query.order_by(Order.created_at.desc()).offset(offset).limit(page_size))
        return {"total": total, "page": page, "page_size": page_size, "items": result.scalars().all()}

    async def update_order_status(self, order_id: str, data: OrderStatusUpdate, updated_by: str) -> Order:
        result = await self.db.execute(select(Order).where(Order.id == order_id))
        order = result.scalar_one_or_none()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        order.status = data.status
        if data.tracking_number:
            order.tracking_number = data.tracking_number
        if data.shipping_provider:
            order.shipping_provider = data.shipping_provider
        if data.status == OrderStatus.DELIVERED:
            from datetime import date
            order.actual_delivery_date = date.today()
        order.updated_by = updated_by
        await self.db.flush()
        return order

    async def record_payment(self, data: PaymentCreate, received_by_id: str) -> Payment:
        result = await self.db.execute(select(Order).where(Order.id == data.order_id))
        order = result.scalar_one_or_none()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        count = (await self.db.execute(select(func.count(Payment.id)))).scalar() + 1
        payment = Payment(
            **data.model_dump(),
            payment_number=f"PAY-{datetime.now().year}-{count:05d}",
            payment_date=datetime.utcnow(),
            received_by_id=received_by_id,
            status="success",
            created_by=received_by_id
        )
        self.db.add(payment)
        # Update order payment status
        total_paid_result = await self.db.execute(
            select(func.sum(Payment.amount)).where(Payment.order_id == data.order_id)
        )
        total_paid = (total_paid_result.scalar() or Decimal("0")) + data.amount
        if total_paid >= order.total_amount:
            order.payment_status = PaymentStatus.PAID
        elif total_paid > 0:
            order.payment_status = PaymentStatus.PARTIAL
        await self.db.flush()
        return payment

    async def get_order_stats(self) -> dict:
        """Dashboard stats for orders."""
        today_orders = (await self.db.execute(
            select(func.count(Order.id)).where(
                and_(Order.is_active == True,
                     func.date(Order.order_date) == func.current_date())
            )
        )).scalar()
        pending_orders = (await self.db.execute(
            select(func.count(Order.id)).where(and_(Order.is_active == True, Order.status == OrderStatus.PENDING))
        )).scalar()
        total_revenue = (await self.db.execute(
            select(func.sum(Order.total_amount)).where(
                and_(Order.is_active == True, Order.payment_status == PaymentStatus.PAID)
            )
        )).scalar() or 0
        return {
            "today_orders": today_orders,
            "pending_orders": pending_orders,
            "total_revenue": float(total_revenue)
        }
