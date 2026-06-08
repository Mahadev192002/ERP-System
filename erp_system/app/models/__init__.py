# app/models/__init__.py
# Import all models here so SQLAlchemy can discover them
# and Alembic can generate proper migrations

from app.models.base import BaseModel
from app.models.user import User, Role, AuditLog, UserRole, UserStatus, user_roles
from app.models.inventory import (
    Category, Supplier, Warehouse, Product,
    ProductStock, StockTransaction,
    ProductStatus, TransactionType
)
from app.models.hr import (
    Department, Employee, Attendance, LeaveRequest, Payroll,
    EmploymentType, LeaveType, LeaveStatus, AttendanceStatus
)
from app.models.finance import (
    Expense, Revenue, Invoice, FinanceTransaction,
    ExpenseStatus, InvoiceStatus, PaymentMethod
)
from app.models.orders import (
    Customer, Order, OrderItem, Payment,
    OrderStatus, PaymentStatus, CustomerType
)

__all__ = [
    "BaseModel",
    "User", "Role", "AuditLog", "UserRole", "UserStatus",
    "Category", "Supplier", "Warehouse", "Product", "ProductStock", "StockTransaction",
    "Department", "Employee", "Attendance", "LeaveRequest", "Payroll",
    "Expense", "Revenue", "Invoice", "FinanceTransaction",
    "Customer", "Order", "OrderItem", "Payment",
]
