# app/services/hr_service.py - HR Business Logic
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_, extract
from fastapi import HTTPException, status
from typing import Optional, List
from datetime import date, datetime
import logging

from app.models.hr import (
    Employee, Department, Attendance, LeaveRequest, Payroll,
    LeaveStatus, AttendanceStatus
)
from app.schemas.hr import (
    EmployeeCreate, EmployeeUpdate, DepartmentCreate,
    AttendanceMarkRequest, LeaveRequestCreate, LeaveApprovalRequest, PayrollCreate
)

logger = logging.getLogger(__name__)


class HRService:
    """HR management business logic."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    # ============================================================
    # DEPARTMENT OPERATIONS
    # ============================================================
    
    async def create_department(self, data: DepartmentCreate, created_by: str) -> Department:
        existing = await self.db.execute(
            select(Department).where(
                or_(Department.name == data.name, Department.code == data.code)
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail="Department name or code already exists")
        
        dept = Department(**data.model_dump(), created_by=created_by)
        self.db.add(dept)
        await self.db.flush()
        return dept
    
    async def get_departments(self) -> List[Department]:
        result = await self.db.execute(
            select(Department).where(Department.is_active == True).order_by(Department.name)
        )
        return result.scalars().all()
    
    async def get_department(self, dept_id: str) -> Department:
        result = await self.db.execute(
            select(Department).where(and_(Department.id == dept_id, Department.is_active == True))
        )
        dept = result.scalar_one_or_none()
        if not dept:
            raise HTTPException(status_code=404, detail="Department not found")
        return dept
    
    # ============================================================
    # EMPLOYEE OPERATIONS
    # ============================================================
    
    async def create_employee(self, data: EmployeeCreate, created_by: str) -> Employee:
        """Create an employee profile."""
        # Check employee ID uniqueness
        existing = await self.db.execute(
            select(Employee).where(Employee.employee_id == data.employee_id)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail=f"Employee ID '{data.employee_id}' already exists")
        
        employee = Employee(**data.model_dump(), created_by=created_by)
        self.db.add(employee)
        await self.db.flush()
        
        logger.info(f"Employee created: {data.employee_id}")
        return employee
    
    async def get_employees(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        department_id: Optional[str] = None,
        employment_type: Optional[str] = None
    ) -> dict:
        """Get paginated employee list."""
        from app.models.user import User
        
        query = select(Employee).join(User, Employee.user_id == User.id).where(
            Employee.is_active == True
        )
        count_query = select(func.count(Employee.id)).where(Employee.is_active == True)
        
        if search:
            search_filter = or_(
                Employee.employee_id.ilike(f"%{search}%"),
                Employee.job_title.ilike(f"%{search}%"),
                User.first_name.ilike(f"%{search}%"),
                User.last_name.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%")
            )
            query = query.where(search_filter)
            count_query = count_query.where(search_filter)
        
        if department_id:
            query = query.where(Employee.department_id == department_id)
            count_query = count_query.where(Employee.department_id == department_id)
        
        if employment_type:
            query = query.where(Employee.employment_type == employment_type)
            count_query = count_query.where(Employee.employment_type == employment_type)
        
        total = (await self.db.execute(count_query)).scalar()
        
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size).order_by(Employee.employee_id)
        
        result = await self.db.execute(query)
        employees = result.scalars().all()
        
        return {"total": total, "page": page, "page_size": page_size, "items": employees}
    
    async def get_employee(self, employee_id: str) -> Employee:
        result = await self.db.execute(
            select(Employee).where(and_(Employee.id == employee_id, Employee.is_active == True))
        )
        emp = result.scalar_one_or_none()
        if not emp:
            raise HTTPException(status_code=404, detail="Employee not found")
        return emp
    
    async def update_employee(self, employee_id: str, data: EmployeeUpdate, updated_by: str) -> Employee:
        emp = await self.get_employee(employee_id)
        update_dict = data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(emp, field, value)
        emp.updated_by = updated_by
        await self.db.flush()
        return emp
    
    # ============================================================
    # ATTENDANCE OPERATIONS
    # ============================================================
    
    async def mark_attendance(self, data: AttendanceMarkRequest, marked_by: str) -> Attendance:
        """Mark daily attendance for an employee."""
        # Check if attendance already marked for this date
        existing = await self.db.execute(
            select(Attendance).where(
                and_(Attendance.employee_id == data.employee_id, Attendance.date == data.date)
            )
        )
        attendance = existing.scalar_one_or_none()
        
        if attendance:
            # Update existing record (e.g., adding check-out time)
            if data.check_in:
                attendance.check_in = data.check_in
            if data.check_out:
                attendance.check_out = data.check_out
                # Calculate working hours
                if attendance.check_in and attendance.check_out:
                    delta = attendance.check_out - attendance.check_in
                    attendance.working_hours = round(delta.total_seconds() / 3600, 2)
            attendance.status = data.status
            attendance.updated_by = marked_by
        else:
            # Create new record
            attendance = Attendance(
                **data.model_dump(),
                created_by=marked_by
            )
            # Calculate hours if both provided
            if data.check_in and data.check_out:
                delta = data.check_out - data.check_in
                attendance.working_hours = round(delta.total_seconds() / 3600, 2)
            
            self.db.add(attendance)
        
        await self.db.flush()
        return attendance
    
    async def get_employee_attendance(
        self, employee_id: str, month: int, year: int
    ) -> List[Attendance]:
        """Get attendance records for a specific month."""
        result = await self.db.execute(
            select(Attendance).where(
                and_(
                    Attendance.employee_id == employee_id,
                    extract("month", Attendance.date) == month,
                    extract("year", Attendance.date) == year
                )
            ).order_by(Attendance.date)
        )
        return result.scalars().all()
    
    # ============================================================
    # LEAVE MANAGEMENT
    # ============================================================
    
    async def submit_leave_request(
        self, employee_id: str, data: LeaveRequestCreate, submitted_by: str
    ) -> LeaveRequest:
        """Submit a leave request."""
        # Calculate total days
        delta = (data.end_date - data.start_date).days + 1
        
        # Check for overlapping leave requests
        existing = await self.db.execute(
            select(LeaveRequest).where(
                and_(
                    LeaveRequest.employee_id == employee_id,
                    LeaveRequest.status.in_([LeaveStatus.PENDING, LeaveStatus.APPROVED]),
                    LeaveRequest.start_date <= data.end_date,
                    LeaveRequest.end_date >= data.start_date
                )
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You already have an overlapping leave request for this period"
            )
        
        leave = LeaveRequest(
            employee_id=employee_id,
            leave_type=data.leave_type,
            start_date=data.start_date,
            end_date=data.end_date,
            total_days=delta,
            reason=data.reason,
            document_url=data.document_url,
            created_by=submitted_by
        )
        self.db.add(leave)
        await self.db.flush()
        
        logger.info(f"Leave request submitted: Employee {employee_id}, {delta} days")
        return leave
    
    async def process_leave_request(
        self, leave_id: str, approver_employee_id: str, data: LeaveApprovalRequest
    ) -> LeaveRequest:
        """Approve or reject a leave request."""
        result = await self.db.execute(
            select(LeaveRequest).where(LeaveRequest.id == leave_id)
        )
        leave = result.scalar_one_or_none()
        if not leave:
            raise HTTPException(status_code=404, detail="Leave request not found")
        
        if leave.status != LeaveStatus.PENDING:
            raise HTTPException(status_code=400, detail="This leave request has already been processed")
        
        leave.status = data.status
        leave.approved_by_id = approver_employee_id
        leave.approved_at = datetime.utcnow()
        leave.rejection_reason = data.rejection_reason
        
        # Deduct leave balance if approved
        if data.status == LeaveStatus.APPROVED:
            employee = await self.get_employee(str(leave.employee_id))
            if leave.leave_type.value == "annual":
                employee.annual_leave_balance = max(0, employee.annual_leave_balance - leave.total_days)
            elif leave.leave_type.value == "sick":
                employee.sick_leave_balance = max(0, employee.sick_leave_balance - leave.total_days)
        
        await self.db.flush()
        logger.info(f"Leave request {leave_id} {data.status} by {approver_employee_id}")
        return leave
    
    # ============================================================
    # PAYROLL OPERATIONS
    # ============================================================
    
    async def generate_payroll(self, data: PayrollCreate, created_by: str) -> Payroll:
        """Generate monthly payroll for an employee."""
        # Check if payroll already exists for this period
        existing = await self.db.execute(
            select(Payroll).where(
                and_(
                    Payroll.employee_id == data.employee_id,
                    Payroll.pay_period_year == data.pay_period_year,
                    Payroll.pay_period_month == data.pay_period_month
                )
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=409,
                detail=f"Payroll already generated for {data.pay_period_month}/{data.pay_period_year}"
            )
        
        # Calculate gross salary
        gross = (
            data.basic_salary + data.hra + data.transport_allowance +
            data.medical_allowance + data.overtime_pay + data.bonus
        )
        
        # Calculate total deductions
        total_deductions = data.pf_deduction + data.income_tax + data.other_deductions
        
        # Calculate net salary
        net_salary = gross - total_deductions
        
        payroll = Payroll(
            **data.model_dump(),
            gross_salary=gross,
            total_deductions=total_deductions,
            net_salary=net_salary,
            created_by=created_by
        )
        self.db.add(payroll)
        await self.db.flush()
        
        logger.info(f"Payroll generated for employee {data.employee_id}, net: {net_salary}")
        return payroll
