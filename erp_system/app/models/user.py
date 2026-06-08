# ============================================================
# app/models/user.py - User & Role Database Models
# ============================================================
# These models define the users, roles, and permissions tables.
# This is the foundation of our RBAC (Role-Based Access Control) system.
#
# RBAC CONCEPT:
# Instead of giving individual permissions to each user,
# we assign users to roles, and roles have permissions.
# Example:
#   User "John" → Role "HR Manager" → Permissions: [view_employees, edit_payroll]
#   User "Jane" → Role "Admin" → Permissions: [all]

import enum
from sqlalchemy import Column, String, Boolean, Enum, Text, ForeignKey, Table, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from app.models.base import BaseModel
from app.db.database import Base


# ============================================================
# ENUMS - Predefined Choices
# ============================================================
# Using Python Enums for role types ensures consistency.
# You can't accidentally assign role "mangaer" (typo).

class UserRole(str, enum.Enum):
    """User role levels in the ERP system."""
    SUPER_ADMIN = "super_admin"    # Full system access
    ADMIN = "admin"                # Company admin access
    MANAGER = "manager"            # Department manager access
    HR = "hr"                      # HR module access
    ACCOUNTANT = "accountant"      # Finance module access
    EMPLOYEE = "employee"          # Basic employee access
    VIEWER = "viewer"              # Read-only access


class UserStatus(str, enum.Enum):
    """User account status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING = "pending"           # Waiting for email verification


# ============================================================
# ASSOCIATION TABLE - Many-to-Many Relationship
# ============================================================
# A user can have multiple roles, and a role can be assigned
# to multiple users. This requires a junction/bridge table.

user_roles = Table(
    "user_roles",                 # Table name in database
    Base.metadata,
    Column(
        "user_id",
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True
    ),
    Column(
        "role_id",
        UUID(as_uuid=True),
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True
    )
)


# ============================================================
# ROLE MODEL
# ============================================================

class Role(BaseModel):
    """
    Role model - defines a set of permissions.
    
    Examples: Admin, HR Manager, Finance Viewer, etc.
    Roles are assigned to users to control what they can do.
    
    Database Table: roles
    """
    __tablename__ = "roles"
    
    # Role identifier (e.g., "admin", "hr_manager")
    name = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="Unique role name (e.g., admin, hr_manager)"
    )
    
    # Human-readable name
    display_name = Column(
        String(100),
        nullable=False,
        comment="Display name shown in UI (e.g., Human Resources Manager)"
    )
    
    # What this role can do (stored as JSON array of permission strings)
    description = Column(
        Text,
        nullable=True,
        comment="Description of what this role can do"
    )
    
    # JSON list of permission strings
    # Example: ["inventory.read", "inventory.write", "hr.read"]
    permissions = Column(
        Text,
        nullable=True,
        comment="JSON array of permission strings"
    )
    
    # Relationships
    # 'secondary' points to the junction table
    users = relationship(
        "User",
        secondary=user_roles,
        back_populates="roles"
    )


# ============================================================
# USER MODEL
# ============================================================

class User(BaseModel):
    """
    User model - represents a person who can log into the ERP system.
    
    This model handles both authentication (can they log in?)
    and authorization (what can they do?).
    
    Database Table: users
    
    Relationships:
    - User can have many Roles (many-to-many via user_roles table)
    - User can have one Employee profile (one-to-one)
    - User creates many AuditLogs (one-to-many)
    """
    __tablename__ = "users"
    
    # --- Login Credentials ---
    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,           # Index because we look up users by email often
        comment="User's email address (used for login)"
    )
    
    # NEVER store plain text passwords!
    # This stores the bcrypt hash from security.py get_password_hash()
    hashed_password = Column(
        String(255),
        nullable=False,
        comment="Bcrypt hashed password (never plain text)"
    )
    
    # --- Profile Information ---
    first_name = Column(String(100), nullable=False, comment="User's first name")
    last_name = Column(String(100), nullable=False, comment="User's last name")
    
    phone = Column(String(20), nullable=True, comment="Contact phone number")
    
    # Profile picture (stored as URL/path, actual file goes to S3)
    avatar_url = Column(String(500), nullable=True, comment="Profile picture URL")
    
    # --- Account Status ---
    status = Column(
        Enum(UserStatus),
        default=UserStatus.ACTIVE,
        nullable=False,
        comment="Current account status"
    )
    
    # Simplified role field for quick access (main role)
    role = Column(
        Enum(UserRole),
        default=UserRole.EMPLOYEE,
        nullable=False,
        index=True,
        comment="Primary role of the user"
    )
    
    # --- Security Fields ---
    is_verified = Column(
        Boolean,
        default=False,
        comment="Has the user verified their email?"
    )
    
    email_verification_token = Column(
        String(255),
        nullable=True,
        comment="Token sent to email for verification"
    )
    
    password_reset_token = Column(
        String(255),
        nullable=True,
        comment="Token for password reset (from forgot password)"
    )
    
    password_reset_expires = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="When the password reset token expires"
    )
    
    # Track failed login attempts (for account lockout)
    failed_login_attempts = Column(
        default=0,
        comment="Number of consecutive failed login attempts"
    )
    
    last_login = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="Timestamp of last successful login"
    )
    
    # --- Multi-Tenant Support ---
    # If this ERP serves multiple companies, each user belongs to one tenant
    tenant_id = Column(
        String(36),
        nullable=True,
        index=True,
        comment="Company/tenant ID for multi-tenant support"
    )
    
    # --- Relationships ---
    # Many-to-many with Role through user_roles junction table
    roles = relationship(
        "Role",
        secondary=user_roles,
        back_populates="users",
        lazy="selectin"  # Load roles automatically with the user
    )
    
    # One-to-one with Employee (a user may have an employee profile)
    employee = relationship(
        "Employee",
        back_populates="user",
        uselist=False,  # uselist=False makes it one-to-one
        lazy="selectin"
    )
    
    # One-to-many with AuditLog
    audit_logs = relationship(
        "AuditLog",
        back_populates="user",
        lazy="dynamic"  # Don't load all logs by default (could be thousands)
    )
    
    @property
    def full_name(self) -> str:
        """Helper property to get full name."""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def is_admin(self) -> bool:
        """Check if user has admin privileges."""
        return self.role in [UserRole.ADMIN, UserRole.SUPER_ADMIN]


# ============================================================
# AUDIT LOG MODEL
# ============================================================

class AuditLog(Base):
    """
    Audit log model - tracks ALL significant actions in the system.
    
    This is critical for enterprise compliance, security auditing,
    and debugging. Every create/update/delete operation is logged.
    
    Example log entry:
    "User admin@company.com updated Employee #1234 salary from $50,000 to $55,000"
    
    Database Table: audit_logs
    """
    __tablename__ = "audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Who did it?
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    
    # What did they do?
    action = Column(
        String(50),
        nullable=False,
        index=True,
        comment="Action type: CREATE, UPDATE, DELETE, LOGIN, etc."
    )
    
    # What was affected?
    resource_type = Column(
        String(100),
        nullable=False,
        comment="The type of resource affected (e.g., User, Product, Order)"
    )
    
    resource_id = Column(
        String(36),
        nullable=True,
        comment="ID of the specific record that was changed"
    )
    
    # What changed?
    old_value = Column(Text, nullable=True, comment="JSON of previous values")
    new_value = Column(Text, nullable=True, comment="JSON of new values")
    
    # Request context
    ip_address = Column(String(45), nullable=True, comment="Client IP address")
    user_agent = Column(String(500), nullable=True, comment="Client browser/app info")
    
    # Description
    description = Column(Text, nullable=True, comment="Human-readable description")
    
    # Timestamp
    created_at = Column(
        DateTime(timezone=True),
        server_default="now()",
        nullable=False,
        index=True
    )
    
    # Relationship back to user
    user = relationship("User", back_populates="audit_logs")
