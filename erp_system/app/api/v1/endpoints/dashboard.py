# app/api/v1/endpoints/dashboard.py - Dashboard & KPI Routes
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, extract
from datetime import datetime, date
from app.db.database import get_db
from app.models.user import User, AuditLog
from app.models.inventory import Product
from app.models.hr import Employee
from app.models.orders import Order, OrderStatus, PaymentStatus
from app.models.finance import Expense, Revenue, ExpenseStatus
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/dashboard", tags=["📊 Dashboard"])


@router.get("/kpi", summary="Key Performance Indicators")
async def get_kpis(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Main dashboard KPIs - shown on the home screen."""
    now = datetime.now()
    current_year = now.year
    current_month = now.month

    # Total users
    total_users = (await db.execute(select(func.count(User.id)).where(User.is_active == True))).scalar()

    # Total employees
    total_employees = (await db.execute(select(func.count(Employee.id)).where(Employee.is_active == True))).scalar()

    # Total products & low stock
    total_products = (await db.execute(select(func.count(Product.id)).where(Product.is_active == True))).scalar()
    low_stock = (await db.execute(
        select(func.count(Product.id)).where(and_(Product.is_active == True, Product.current_stock <= Product.minimum_stock))
    )).scalar()

    # Orders this month
    monthly_orders = (await db.execute(
        select(func.count(Order.id)).where(
            and_(Order.is_active == True,
                 extract("year", Order.order_date) == current_year,
                 extract("month", Order.order_date) == current_month)
        )
    )).scalar()

    # Revenue this month
    monthly_revenue = (await db.execute(
        select(func.sum(Order.total_amount)).where(
            and_(Order.is_active == True,
                 Order.payment_status == PaymentStatus.PAID,
                 extract("year", Order.order_date) == current_year,
                 extract("month", Order.order_date) == current_month)
        )
    )).scalar() or 0

    # Pending orders
    pending_orders = (await db.execute(
        select(func.count(Order.id)).where(and_(Order.is_active == True, Order.status == OrderStatus.PENDING))
    )).scalar()

    # Pending expenses
    pending_expenses = (await db.execute(
        select(func.count(Expense.id)).where(and_(Expense.is_active == True, Expense.status == ExpenseStatus.PENDING))
    )).scalar()

    return {
        "total_users": total_users,
        "total_employees": total_employees,
        "total_products": total_products,
        "low_stock_products": low_stock,
        "monthly_orders": monthly_orders,
        "monthly_revenue": float(monthly_revenue),
        "pending_orders": pending_orders,
        "pending_expenses": pending_expenses,
        "generated_at": datetime.utcnow().isoformat()
    }


@router.get("/revenue-chart", summary="Monthly revenue for chart")
async def revenue_chart(
    year: int = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Returns monthly revenue data for the last 12 months (for bar/line chart)."""
    if not year:
        year = datetime.now().year

    result = await db.execute(
        select(
            extract("month", Order.order_date).label("month"),
            func.sum(Order.total_amount).label("revenue"),
            func.count(Order.id).label("order_count")
        ).where(
            and_(
                Order.is_active == True,
                Order.payment_status == PaymentStatus.PAID,
                extract("year", Order.order_date) == year
            )
        ).group_by(extract("month", Order.order_date)).order_by(extract("month", Order.order_date))
    )
    rows = result.all()

    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    chart_data = [{"month": months[i], "revenue": 0, "orders": 0} for i in range(12)]
    for row in rows:
        idx = int(row.month) - 1
        chart_data[idx]["revenue"] = float(row.revenue or 0)
        chart_data[idx]["orders"] = row.order_count
    return {"year": year, "data": chart_data}


@router.get("/recent-activity", summary="Recent audit logs")
async def recent_activity(
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get recent system activity for the dashboard feed."""
    result = await db.execute(
        select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
    )
    logs = result.scalars().all()
    return [
        {
            "id": str(log.id),
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "description": log.description,
            "created_at": log.created_at.isoformat() if log.created_at else None
        }
        for log in logs
    ]


@router.get("/inventory-summary", summary="Inventory analytics")
async def inventory_summary(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from app.models.inventory import Category
    result = await db.execute(
        select(Category.name, func.count(Product.id), func.sum(Product.current_stock))
        .join(Product, Product.category_id == Category.id, isouter=True)
        .where(Product.is_active == True)
        .group_by(Category.name)
    )
    rows = result.all()
    return [{"category": r[0], "product_count": r[1] or 0, "total_stock": int(r[2] or 0)} for r in rows]
