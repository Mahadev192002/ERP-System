# app/api/v1/endpoints/hr.py - HR API Routes
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.db.database import get_db
from app.services.hr_service import HRService
from app.schemas.hr import (
    DepartmentCreate, DepartmentResponse, EmployeeCreate, EmployeeUpdate, EmployeeResponse,
    AttendanceMarkRequest, AttendanceResponse, LeaveRequestCreate, LeaveApprovalRequest,
    LeaveRequestResponse, PayrollCreate, PayrollResponse
)
from app.schemas.user import MessageResponse
from app.core.dependencies import get_current_user, get_hr_or_above, get_manager_or_above
from app.models.user import User
from typing import List

router = APIRouter(prefix="/hr", tags=["👔 Human Resources"])

@router.get("/departments", response_model=List[DepartmentResponse])
async def list_departments(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await HRService(db).get_departments()

@router.post("/departments", response_model=DepartmentResponse, status_code=201)
async def create_department(data: DepartmentCreate, current_user: User = Depends(get_hr_or_above), db: AsyncSession = Depends(get_db)):
    dept = await HRService(db).create_department(data, str(current_user.id))
    await db.commit(); await db.refresh(dept)
    return dept

@router.get("/employees", summary="List employees")
async def list_employees(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None, department_id: Optional[str] = None,
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    return await HRService(db).get_employees(page, page_size, search, department_id)

@router.post("/employees", response_model=EmployeeResponse, status_code=201)
async def create_employee(data: EmployeeCreate, current_user: User = Depends(get_hr_or_above), db: AsyncSession = Depends(get_db)):
    emp = await HRService(db).create_employee(data, str(current_user.id))
    await db.commit(); await db.refresh(emp)
    return emp

@router.get("/employees/{employee_id}", response_model=EmployeeResponse)
async def get_employee(employee_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await HRService(db).get_employee(employee_id)

@router.put("/employees/{employee_id}", response_model=EmployeeResponse)
async def update_employee(employee_id: str, data: EmployeeUpdate, current_user: User = Depends(get_hr_or_above), db: AsyncSession = Depends(get_db)):
    emp = await HRService(db).update_employee(employee_id, data, str(current_user.id))
    await db.commit(); await db.refresh(emp)
    return emp

@router.post("/attendance", response_model=AttendanceResponse, status_code=201)
async def mark_attendance(data: AttendanceMarkRequest, current_user: User = Depends(get_hr_or_above), db: AsyncSession = Depends(get_db)):
    att = await HRService(db).mark_attendance(data, str(current_user.id))
    await db.commit(); await db.refresh(att)
    return att

@router.get("/attendance/{employee_id}")
async def get_attendance(
    employee_id: str, month: int = Query(..., ge=1, le=12), year: int = Query(..., ge=2000),
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    return await HRService(db).get_employee_attendance(employee_id, month, year)

@router.post("/leave-requests", response_model=LeaveRequestResponse, status_code=201)
async def submit_leave(data: LeaveRequestCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if not hasattr(current_user, 'employee') or not current_user.employee:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="User has no employee profile")
    leave = await HRService(db).submit_leave_request(str(current_user.employee.id), data, str(current_user.id))
    await db.commit(); await db.refresh(leave)
    return leave

@router.put("/leave-requests/{leave_id}/process", response_model=LeaveRequestResponse)
async def process_leave(leave_id: str, data: LeaveApprovalRequest, current_user: User = Depends(get_manager_or_above), db: AsyncSession = Depends(get_db)):
    leave = await HRService(db).process_leave_request(leave_id, str(current_user.id), data)
    await db.commit(); await db.refresh(leave)
    return leave

@router.post("/payroll", response_model=PayrollResponse, status_code=201)
async def generate_payroll(data: PayrollCreate, current_user: User = Depends(get_hr_or_above), db: AsyncSession = Depends(get_db)):
    payroll = await HRService(db).generate_payroll(data, str(current_user.id))
    await db.commit(); await db.refresh(payroll)
    return payroll
