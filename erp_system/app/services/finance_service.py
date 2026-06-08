# app/services/finance_service.py - Finance Business Logic
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, extract
from fastapi import HTTPException, status
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal
import logging, uuid

from app.models.finance import Expense, Revenue, Invoice, FinanceTransaction, ExpenseStatus, InvoiceStatus
from app.schemas.finance import ExpenseCreate, InvoiceCreate, RevenueCreate

logger = logging.getLogger(__name__)


class FinanceService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_expense(self, data: ExpenseCreate, submitted_by_id: str) -> Expense:
        expense = Expense(**data.model_dump(), submitted_by_id=submitted_by_id, created_by=submitted_by_id)
        self.db.add(expense)
        await self.db.flush()
        logger.info(f"Expense created: {data.title} - {data.amount}")
        return expense

    async def get_expenses(self, page=1, page_size=20, status=None, submitted_by=None,
                           start_date=None, end_date=None) -> dict:
        query = select(Expense).where(Expense.is_active == True)
        count_query = select(func.count(Expense.id)).where(Expense.is_active == True)
        if status:
            query = query.where(Expense.status == status)
            count_query = count_query.where(Expense.status == status)
        if submitted_by:
            query = query.where(Expense.submitted_by_id == submitted_by)
            count_query = count_query.where(Expense.submitted_by_id == submitted_by)
        if start_date:
            query = query.where(Expense.expense_date >= start_date)
            count_query = count_query.where(Expense.expense_date >= start_date)
        if end_date:
            query = query.where(Expense.expense_date <= end_date)
            count_query = count_query.where(Expense.expense_date <= end_date)
        total = (await self.db.execute(count_query)).scalar()
        offset = (page - 1) * page_size
        result = await self.db.execute(query.order_by(Expense.created_at.desc()).offset(offset).limit(page_size))
        return {"total": total, "page": page, "page_size": page_size, "items": result.scalars().all()}

    async def approve_expense(self, expense_id: str, approved_by_id: str, approve: bool, reason: str = None) -> Expense:
        result = await self.db.execute(select(Expense).where(Expense.id == expense_id))
        expense = result.scalar_one_or_none()
        if not expense:
            raise HTTPException(status_code=404, detail="Expense not found")
        if expense.status != ExpenseStatus.PENDING:
            raise HTTPException(status_code=400, detail="Expense is not in pending status")
        expense.status = ExpenseStatus.APPROVED if approve else ExpenseStatus.REJECTED
        expense.approved_by_id = approved_by_id
        expense.approved_at = datetime.utcnow()
        expense.rejection_reason = reason
        await self.db.flush()
        return expense

    async def create_invoice(self, data: InvoiceCreate, created_by: str) -> Invoice:
        year = datetime.now().year
        count_result = await self.db.execute(
            select(func.count(Invoice.id)).where(extract("year", Invoice.created_at) == year)
        )
        count = count_result.scalar() + 1
        invoice_number = f"INV-{year}-{count:05d}"
        invoice = Invoice(**data.model_dump(), invoice_number=invoice_number, created_by=created_by)
        self.db.add(invoice)
        await self.db.flush()
        logger.info(f"Invoice created: {invoice_number}")
        return invoice

    async def get_invoices(self, page=1, page_size=20, status=None, customer_id=None) -> dict:
        query = select(Invoice).where(Invoice.is_active == True)
        count_query = select(func.count(Invoice.id)).where(Invoice.is_active == True)
        if status:
            query = query.where(Invoice.status == status)
            count_query = count_query.where(Invoice.status == status)
        if customer_id:
            query = query.where(Invoice.customer_id == customer_id)
            count_query = count_query.where(Invoice.customer_id == customer_id)
        total = (await self.db.execute(count_query)).scalar()
        offset = (page - 1) * page_size
        result = await self.db.execute(query.order_by(Invoice.created_at.desc()).offset(offset).limit(page_size))
        return {"total": total, "page": page, "page_size": page_size, "items": result.scalars().all()}

    async def create_revenue(self, data: RevenueCreate, created_by: str) -> Revenue:
        revenue = Revenue(**data.model_dump(), created_by=created_by)
        self.db.add(revenue)
        await self.db.flush()
        return revenue

    async def get_financial_summary(self, year: int, month: int = None) -> dict:
        """Get financial summary - total revenue, expenses, net profit."""
        rev_query = select(func.sum(Revenue.amount)).where(extract("year", Revenue.revenue_date) == year)
        exp_query = select(func.sum(Expense.amount)).where(
            and_(extract("year", Expense.expense_date) == year, Expense.status == ExpenseStatus.APPROVED)
        )
        if month:
            rev_query = rev_query.where(extract("month", Revenue.revenue_date) == month)
            exp_query = exp_query.where(extract("month", Expense.expense_date) == month)
        total_revenue = (await self.db.execute(rev_query)).scalar() or Decimal("0")
        total_expenses = (await self.db.execute(exp_query)).scalar() or Decimal("0")
        return {
            "total_revenue": float(total_revenue),
            "total_expenses": float(total_expenses),
            "net_profit": float(total_revenue - total_expenses),
            "profit_margin": float((total_revenue - total_expenses) / total_revenue * 100) if total_revenue > 0 else 0
        }
