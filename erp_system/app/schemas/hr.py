# app/schemas/hr.py - HR Pydantic Schemas
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, date
from uuid import UUID
from decimal import Decimal
from app.models.hr import EmploymentType, LeaveType, LeaveStatus, AttendanceStatus


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# Department Schemas
class DepartmentCreate(BaseModel):
    name: str = Field(..., example="Engineering")
    code: str = Field(..., min_length=2, max_length=20, example="ENG")
    description: Optional[str] = None
    budget: Optional[Decimal] = None
    cost_center: Optional[str] = None


class DepartmentResponse(BaseSchema):
    id: UUID
    name: str
    code: str
    description: Optional[str] = None
    budget: Optional[Decimal] = None
    cost_center: Optional[str] = None
    head_id: Optional[UUID] = None
    is_active: bool
    created_at: datetime


# Employee Schemas
class EmployeeCreate(BaseModel):
    user_id: UUID = Field(..., description="Must link to an existing user account")
    employee_id: str = Field(..., example="EMP001")
    department_id: Optional[UUID] = None
    manager_id: Optional[UUID] = None
    job_title: str = Field(..., example="Software Engineer")
    employment_type: EmploymentType = Field(default=EmploymentType.FULL_TIME)
    hire_date: date = Field(..., example="2024-01-15")
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    basic_salary: Optional[Decimal] = Field(None, ge=0, example=50000.00)
    bank_name: Optional[str] = None
    bank_account_number: Optional[str] = None
    bank_ifsc: Optional[str] = None
    pan_number: Optional[str] = None
    annual_leave_balance: float = Field(default=21.0)
    sick_leave_balance: float = Field(default=10.0)


class EmployeeUpdate(BaseModel):
    department_id: Optional[UUID] = None
    manager_id: Optional[UUID] = None
    job_title: Optional[str] = None
    employment_type: Optional[EmploymentType] = None
    basic_salary: Optional[Decimal] = None
    address: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None


class EmployeeResponse(BaseSchema):
    id: UUID
    user_id: UUID
    employee_id: str
    department_id: Optional[UUID] = None
    manager_id: Optional[UUID] = None
    job_title: str
    employment_type: EmploymentType
    hire_date: date
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    basic_salary: Optional[Decimal] = None
    annual_leave_balance: float
    sick_leave_balance: float
    is_active: bool
    created_at: datetime


# Attendance Schemas
class AttendanceMarkRequest(BaseModel):
    employee_id: UUID
    date: date
    status: AttendanceStatus = AttendanceStatus.PRESENT
    check_in: Optional[datetime] = None
    check_out: Optional[datetime] = None
    notes: Optional[str] = None


class AttendanceResponse(BaseSchema):
    id: UUID
    employee_id: UUID
    date: date
    check_in: Optional[datetime] = None
    check_out: Optional[datetime] = None
    working_hours: Optional[float] = None
    overtime_hours: float = 0
    status: AttendanceStatus
    notes: Optional[str] = None
    created_at: datetime


# Leave Request Schemas
class LeaveRequestCreate(BaseModel):
    leave_type: LeaveType
    start_date: date
    end_date: date
    reason: Optional[str] = None
    document_url: Optional[str] = None


class LeaveApprovalRequest(BaseModel):
    status: LeaveStatus  # approved or rejected
    rejection_reason: Optional[str] = None


class LeaveRequestResponse(BaseSchema):
    id: UUID
    employee_id: UUID
    leave_type: LeaveType
    start_date: date
    end_date: date
    total_days: float
    reason: Optional[str] = None
    status: LeaveStatus
    approved_by_id: Optional[UUID] = None
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    created_at: datetime


# Payroll Schemas
class PayrollCreate(BaseModel):
    employee_id: UUID
    pay_period_year: int = Field(..., ge=2000, le=2100, example=2024)
    pay_period_month: int = Field(..., ge=1, le=12, example=11)
    basic_salary: Decimal = Field(..., ge=0)
    hra: Decimal = Field(default=0, ge=0)
    transport_allowance: Decimal = Field(default=0, ge=0)
    medical_allowance: Decimal = Field(default=0, ge=0)
    overtime_pay: Decimal = Field(default=0, ge=0)
    bonus: Decimal = Field(default=0, ge=0)
    pf_deduction: Decimal = Field(default=0, ge=0)
    income_tax: Decimal = Field(default=0, ge=0)
    other_deductions: Decimal = Field(default=0, ge=0)
    working_days: Optional[int] = None
    days_present: Optional[int] = None


class PayrollResponse(BaseSchema):
    id: UUID
    employee_id: UUID
    pay_period_year: int
    pay_period_month: int
    gross_salary: Decimal
    total_deductions: Decimal
    net_salary: Decimal
    is_paid: bool
    paid_date: Optional[datetime] = None
    payment_reference: Optional[str] = None
    created_at: datetime
