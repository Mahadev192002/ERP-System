# ============================================================
# app/schemas/user.py - Pydantic Schemas for Users & Auth
# ============================================================
# Schemas define the shape of data coming IN (requests) and going OUT (responses).
# They are different from Models (which define database tables).
#
# WHY SEPARATE SCHEMAS FROM MODELS?
# - Models have ALL fields including sensitive ones (hashed_password)
# - Schemas expose only what's appropriate for each API operation
# - Input schemas validate what users send (prevents bad data)
# - Output schemas control what users receive (no password leaks!)
# - Different operations need different data shapes

from pydantic import BaseModel, EmailStr, Field, validator, ConfigDict
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from app.models.user import UserRole, UserStatus


# ============================================================
# BASE SCHEMA - Common configuration
# ============================================================

class BaseSchema(BaseModel):
    """
    Base schema class with common configuration.
    
    model_config with from_attributes=True allows schemas to be
    created from SQLAlchemy model instances (ORM objects).
    Without this, you'd have to manually convert ORM → dict → schema.
    """
    model_config = ConfigDict(from_attributes=True)


# ============================================================
# USER SCHEMAS
# ============================================================

class UserCreate(BaseModel):
    """
    Schema for creating a new user.
    Only include fields that the CREATOR should provide.
    """
    email: EmailStr = Field(..., example="john.doe@company.com")
    password: str = Field(
        ...,
        min_length=8,
        example="SecurePass@123",
        description="Must be at least 8 characters"
    )
    first_name: str = Field(..., min_length=1, max_length=100, example="John")
    last_name: str = Field(..., min_length=1, max_length=100, example="Doe")
    phone: Optional[str] = Field(None, example="+91-9876543210")
    role: UserRole = Field(default=UserRole.EMPLOYEE, example="employee")
    tenant_id: Optional[str] = Field(None, description="Company/tenant ID")
    
    @validator("password")
    def validate_password(cls, v):
        """
        Password must meet security requirements.
        This validator runs automatically when creating a UserCreate instance.
        """
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class UserUpdate(BaseModel):
    """
    Schema for updating a user. All fields are optional
    (user might only want to update their name, not everything).
    """
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = None
    avatar_url: Optional[str] = None


class UserAdminUpdate(UserUpdate):
    """
    Schema for admin updating a user (includes role/status changes).
    Only admins can change user roles and status.
    """
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None


class UserResponse(BaseSchema):
    """
    Schema for user data returned in API responses.
    
    IMPORTANT: Does NOT include hashed_password or security tokens.
    This ensures sensitive data never leaks through the API.
    """
    id: UUID
    email: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    role: UserRole
    status: UserStatus
    is_verified: bool
    last_login: Optional[datetime] = None
    tenant_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


class UserListResponse(BaseModel):
    """Paginated list of users."""
    total: int
    page: int
    page_size: int
    items: List[UserResponse]


# ============================================================
# AUTH SCHEMAS
# ============================================================

class LoginRequest(BaseModel):
    """Login credentials from user."""
    email: EmailStr = Field(..., example="admin@company.com")
    password: str = Field(..., example="Admin@123!")


class TokenResponse(BaseModel):
    """
    Response after successful login.
    Contains both access token (short-lived) and refresh token (long-lived).
    """
    access_token: str = Field(..., description="JWT access token (expires in 30 min)")
    refresh_token: str = Field(..., description="JWT refresh token (expires in 7 days)")
    token_type: str = Field(default="bearer", description="Always 'bearer'")
    expires_in: int = Field(..., description="Access token expiry in seconds")
    user: UserResponse = Field(..., description="Logged-in user details")


class RefreshTokenRequest(BaseModel):
    """Request to get a new access token using a refresh token."""
    refresh_token: str = Field(..., description="The refresh token from login")


class PasswordChangeRequest(BaseModel):
    """Request to change password (when user is logged in)."""
    current_password: str = Field(..., description="Current password for verification")
    new_password: str = Field(..., min_length=8, description="New password")
    
    @validator("new_password")
    def validate_new_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class ForgotPasswordRequest(BaseModel):
    """Request to start the forgot password flow."""
    email: EmailStr = Field(..., example="user@company.com")


class ResetPasswordRequest(BaseModel):
    """Request to reset password using the email token."""
    token: str = Field(..., description="Password reset token from email")
    new_password: str = Field(..., min_length=8)
    
    @validator("new_password")
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


# ============================================================
# COMMON RESPONSE SCHEMAS
# ============================================================

class MessageResponse(BaseModel):
    """Generic message response for operations that don't return data."""
    message: str = Field(..., example="Operation completed successfully")
    success: bool = Field(default=True)


class PaginationParams(BaseModel):
    """Common pagination parameters for list endpoints."""
    page: int = Field(default=1, ge=1, description="Page number (starts from 1)")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page (max 100)")
    
    @property
    def offset(self) -> int:
        """Calculate database offset from page number."""
        return (self.page - 1) * self.page_size
