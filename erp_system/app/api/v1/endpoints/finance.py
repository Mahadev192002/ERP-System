# app/api/v1/endpoints/finance.py - Finance API Routes
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from datetime import date
from app.db.database import get_db
from app.services.finance_service import FinanceService
from app.schemas.finance import ExpenseCreate, ExpenseResponse, InvoiceCreate, InvoiceResponse, RevenueCreate, RevenueResponse
from app.core.dependencies import get_current_user, get_finance_user, get_manager_or_above
from app.models.user import User

router = APIRouter(prefix="/finance", tags=["💰 Finance"])

@router.get("/expenses", summary="List expenses")
async def list_expenses(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None, start_date: Optional[date] = None, end_date: Optional[date] = None,
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    return await FinanceService(db).get_expenses(page, page_size, status, None, start_date, end_date)

@router.post("/expenses", response_model=ExpenseResponse, status_code=201)
async def create_expense(data: ExpenseCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = FinanceService(db)
    expense = await svc.create_expense(data, str(current_user.id))
    await db.commit(); await db.refresh(expense)
    return expense

@router.put("/expenses/{expense_id}/approve", response_model=ExpenseResponse)
async def approve_expense(
    expense_id: str,
    approve: bool = Query(..., description="True=approve, False=reject"),
    reason: Optional[str] = Query(None),
    current_user: User = Depends(get_manager_or_above),
    db: AsyncSession = Depends(get_db)
):
    svc = FinanceService(db)
    expense = await svc.approve_expense(expense_id, str(current_user.id), approve, reason)
    await db.commit(); await db.refresh(expense)
    return expense

@router.get("/invoices", summary="List invoices")
async def list_invoices(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None, customer_id: Optional[str] = None,
    current_user: User = Depends(get_finance_user), db: AsyncSession = Depends(get_db)
):
    return await FinanceService(db).get_invoices(page, page_size, status, customer_id)

@router.post("/invoices", response_model=InvoiceResponse, status_code=201)
async def create_invoice(data: InvoiceCreate, current_user: User = Depends(get_finance_user), db: AsyncSession = Depends(get_db)):
    svc = FinanceService(db)
    invoice = await svc.create_invoice(data, str(current_user.id))
    await db.commit(); await db.refresh(invoice)
    return invoice

@router.get("/revenues", summary="List revenues")
async def list_revenues(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_finance_user), db: AsyncSession = Depends(get_db)
):
    return await FinanceService(db).get_expenses(page, page_size)

@router.post("/revenues", response_model=RevenueResponse, status_code=201)
async def create_revenue(data: RevenueCreate, current_user: User = Depends(get_finance_user), db: AsyncSession = Depends(get_db)):
    svc = FinanceService(db)
    rev = await svc.create_revenue(data, str(current_user.id))
    await db.commit(); await db.refresh(rev)
    return rev

@router.get("/summary", summary="Financial summary / P&L")
async def financial_summary(
    year: int = Query(..., example=2024),
    month: Optional[int] = Query(None, ge=1, le=12),
    current_user: User = Depends(get_finance_user),
    db: AsyncSession = Depends(get_db)
):
    """Get profit & loss summary for a given period."""
    return await FinanceService(db).get_financial_summary(year, month)
