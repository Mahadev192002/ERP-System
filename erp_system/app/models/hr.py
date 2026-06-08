# ============================================================
# app/models/hr.py - Human Resources Management Models
# ============================================================
# These models handle all HR-related data:
# - Departments & organizational structure
# - Employee profiles (linked to User accounts)
# - Attendance tracking
# - Leave management
# - Payroll records

import enum
from sqlalchemy import Column, String, Integer, Float, Text, Boolean, ForeignKey, Enum, Numeric, DateTime, Date
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class EmploymentType(str, enum.Enum):
    """Type of employment contract."""
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERN = "intern"
    CONSULTANT = "consultant"


class LeaveType(str, enum.Enum):
    """Types of leave available."""
    ANNUAL = "annual"           # Paid annual leave
    SICK = "sick"               # Sick leave
    MATERNITY = "maternity"     # Maternity leave
    PATERNITY = "paternity"     # Paternity leave
    UNPAID = "unpaid"           # Unpaid leave
    EMERGENCY = "emergency"     # Emergency leave
    COMPENSATORY = "compensatory"  # Comp off


class LeaveStatus(str, enum.Enum):
    """Status of a leave request."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class AttendanceStatus(str, enum.Enum):
    """Daily attendance status."""
    PRESENT = "present"
    ABSENT = "absent"
    HALF_DAY = "half_day"
    WORK_FROM_HOME = "work_from_home"
    ON_LEAVE = "on_leave"
    HOLIDAY = "holiday"


# ============================================================
# DEPARTMENT MODEL
# ============================================================

class Department(BaseModel):
    """
    Department model - organizational unit.
    
    Example departments: Engineering, Sales, HR, Finance, Operations
    
    Database Table: departments
    """
    __tablename__ = "departments"
    
    name = Column(String(100), nullable=False, unique=True, comment="Department name")
    code = Column(String(20), nullable=False, unique=True, comment="Short code (e.g., ENG, HR, FIN)")
    description = Column(Text, nullable=True)
    
    # Department head (an employee)
    head_id = Column(
        UUID(as_uuid=True),
        ForeignKey("employees.id"),
        nullable=True,
        comment="Employee ID of the department head/manager"
    )
    
    # Budget allocation
    budget = Column(Numeric(15, 2), nullable=True, comment="Annual department budget")
    
    # Cost center for accounting
    cost_center = Column(String(50), nullable=True, comment="Accounting cost center code")
    
    # Relationships
    employees = relationship("Employee", back_populates="department", foreign_keys="Employee.department_id")
    head = relationship("Employee", foreign_keys=[head_id])


# ============================================================
# EMPLOYEE MODEL
# ============================================================

class Employee(BaseModel):
    """
    Employee profile model.
    
    IMPORTANT: This is separate from the User model!
    - User model = login credentials + permissions
    - Employee model = HR information (salary, department, etc.)
    - An Employee always has a linked User account
    - Not all Users are Employees (e.g., external consultants with login access)
    
    Database Table: employees
    
    Relationships:
    - Employee belongs to one Department
    - Employee reports to one Manager (another Employee - self-referential)
    - Employee has one User account
    - Employee has many Attendance records
    - Employee has many Leave requests
    - Employee has many Payroll records
    """
    __tablename__ = "employees"
    
    # Link to User account (for login)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        unique=True,   # One user = one employee
        nullable=False,
        comment="Linked user account for login"
    )
    
    # Employee identification
    employee_id = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
        comment="Company-assigned employee ID (e.g., EMP001)"
    )
    
    # Department
    department_id = Column(
        UUID(as_uuid=True),
        ForeignKey("departments.id"),
        nullable=True,
        index=True
    )
    
    # Reporting manager (self-referential relationship)
    # manager_id points to another Employee's id
    manager_id = Column(
        UUID(as_uuid=True),
        ForeignKey("employees.id"),
        nullable=True,
        comment="Direct manager/supervisor"
    )
    
    # Job details
    job_title = Column(String(200), nullable=False, comment="Job title/designation")
    employment_type = Column(Enum(EmploymentType), default=EmploymentType.FULL_TIME)
    
    # Key dates
    date_of_birth = Column(Date, nullable=True)
    hire_date = Column(Date, nullable=False, comment="Date employee joined the company")
    probation_end_date = Column(Date, nullable=True)
    termination_date = Column(Date, nullable=True, comment="If employee left")
    
    # Personal information
    gender = Column(String(20), nullable=True)
    nationality = Column(String(100), nullable=True)
    address = Column(Text, nullable=True)
    emergency_contact_name = Column(String(200), nullable=True)
    emergency_contact_phone = Column(String(20), nullable=True)
    
    # Compensation (in local currency)
    basic_salary = Column(Numeric(12, 2), nullable=True, comment="Basic monthly salary")
    
    # Bank details for payroll
    bank_name = Column(String(100), nullable=True)
    bank_account_number = Column(String(50), nullable=True)
    bank_ifsc = Column(String(20), nullable=True, comment="IFSC code for Indian banks")
    
    # Government IDs
    pan_number = Column(String(20), nullable=True, comment="PAN (India) or Tax ID")
    aadhar_number = Column(String(20), nullable=True, comment="Aadhar (India) or National ID")
    pf_number = Column(String(50), nullable=True, comment="Provident Fund number")
    
    # Leave balances (how many days remaining)
    annual_leave_balance = Column(Float, default=0, comment="Remaining annual leave days")
    sick_leave_balance = Column(Float, default=0, comment="Remaining sick leave days")
    
    # Skills and qualifications
    skills = Column(Text, nullable=True, comment="JSON array of skills")
    qualifications = Column(Text, nullable=True, comment="Education/certifications JSON")
    
    # Relationships
    user = relationship("User", back_populates="employee")
    department = relationship("Department", back_populates="employees", foreign_keys=[department_id])
    manager = relationship("Employee", remote_side="Employee.id", foreign_keys=[manager_id])
    subordinates = relationship("Employee", foreign_keys=[manager_id])
    attendance_records = relationship("Attendance", back_populates="employee")
    leave_requests = relationship("LeaveRequest", back_populates="employee",    foreign_keys="LeaveRequest.employee_id"
)
    payroll_records = relationship("Payroll", back_populates="employee")


# ============================================================
# ATTENDANCE MODEL
# ============================================================

class Attendance(BaseModel):
    """
    Daily attendance record for each employee.
    
    Tracks when employees check in/out and calculates hours worked.
    
    Database Table: attendance
    """
    __tablename__ = "attendance"
    
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False, index=True)
    
    # Date of this attendance record
    date = Column(Date, nullable=False, index=True)
    
    # Check-in and check-out times
    check_in = Column(DateTime(timezone=True), nullable=True, comment="Time employee arrived")
    check_out = Column(DateTime(timezone=True), nullable=True, comment="Time employee left")
    
    # Calculated hours (filled automatically)
    working_hours = Column(Float, nullable=True, comment="Total hours worked that day")
    overtime_hours = Column(Float, default=0, comment="Hours worked beyond standard hours")
    
    status = Column(
        Enum(AttendanceStatus),
        default=AttendanceStatus.PRESENT,
        nullable=False
    )
    
    # Location tracking (optional)
    check_in_location = Column(String(200), nullable=True, comment="GPS or office location")
    check_out_location = Column(String(200), nullable=True)
    
    notes = Column(Text, nullable=True)
    
    # Relationship
    employee = relationship("Employee", back_populates="attendance_records",foreign_keys=[employee_id])

    
# ============================================================
# LEAVE REQUEST MODEL
# ============================================================

class LeaveRequest(BaseModel):
    """
    Employee leave request model.
    
    Flow: Employee submits request → Manager approves/rejects
    
    Database Table: leave_requests
    """
    __tablename__ = "leave_requests"
    
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False, index=True)
    
    leave_type = Column(Enum(LeaveType), nullable=False)
    
    # Leave period
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    total_days = Column(Float, nullable=False, comment="Number of leave days requested")
    
    reason = Column(Text, nullable=True, comment="Reason for leave")
    
    # Approval workflow
    status = Column(Enum(LeaveStatus), default=LeaveStatus.PENDING, nullable=False)
    
    approved_by_id = Column(
        UUID(as_uuid=True),
        ForeignKey("employees.id"),
        nullable=True,
        comment="Manager who approved/rejected"
    )
    approved_at = Column(DateTime(timezone=True), nullable=True)
    rejection_reason = Column(Text, nullable=True)
    
    # Supporting document (e.g., medical certificate)
    document_url = Column(String(500), nullable=True)
    
    # Relationships
    employee = relationship("Employee", back_populates="leave_requests", foreign_keys=[employee_id])
    approved_by = relationship("Employee", foreign_keys=[approved_by_id])


# ============================================================
# PAYROLL MODEL
# ============================================================

class Payroll(BaseModel):
    """
    Monthly payroll record for each employee.
    
    Calculated and processed by HR/Finance each month.
    Includes all earnings, deductions, and net pay.
    
    Database Table: payroll
    """
    __tablename__ = "payroll"
    
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False, index=True)
    
    # Pay period
    pay_period_year = Column(Integer, nullable=False, comment="Year of this payroll (e.g., 2024)")
    pay_period_month = Column(Integer, nullable=False, comment="Month of this payroll (1-12)")
    
    # Earnings (all in local currency)
    basic_salary = Column(Numeric(12, 2), nullable=False, comment="Base monthly salary")
    hra = Column(Numeric(12, 2), default=0, comment="House Rent Allowance")
    transport_allowance = Column(Numeric(12, 2), default=0)
    medical_allowance = Column(Numeric(12, 2), default=0)
    overtime_pay = Column(Numeric(12, 2), default=0)
    bonus = Column(Numeric(12, 2), default=0)
    other_allowances = Column(Numeric(12, 2), default=0)
    
    # Calculated gross
    gross_salary = Column(Numeric(12, 2), nullable=False, comment="Total before deductions")
    
    # Deductions
    pf_deduction = Column(Numeric(12, 2), default=0, comment="Provident Fund deduction")
    esic_deduction = Column(Numeric(12, 2), default=0, comment="Employee State Insurance")
    income_tax = Column(Numeric(12, 2), default=0, comment="TDS / Income tax")
    professional_tax = Column(Numeric(12, 2), default=0)
    loan_deduction = Column(Numeric(12, 2), default=0, comment="Loan repayment deduction")
    other_deductions = Column(Numeric(12, 2), default=0)
    
    total_deductions = Column(Numeric(12, 2), nullable=False)
    
    # Net Pay
    net_salary = Column(Numeric(12, 2), nullable=False, comment="Amount actually paid to employee")
    
    # Attendance summary for this month
    working_days = Column(Integer, nullable=True, comment="Total working days in month")
    days_present = Column(Integer, nullable=True)
    days_absent = Column(Integer, nullable=True)
    
    # Status
    is_paid = Column(Boolean, default=False, comment="Has payroll been processed and paid?")
    paid_date = Column(DateTime(timezone=True), nullable=True, comment="When was it paid?")
    payment_reference = Column(String(100), nullable=True, comment="Bank transfer reference")
    
    # Relationship
    employee = relationship("Employee", back_populates="payroll_records")
