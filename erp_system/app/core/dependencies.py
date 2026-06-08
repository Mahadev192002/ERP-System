# ============================================================
# app/core/dependencies.py - FastAPI Dependency Injection
# ============================================================
# Dependencies are reusable functions that FastAPI automatically
# calls before your endpoint handler.
#
# HOW IT WORKS:
# @router.get("/protected")
# async def my_endpoint(current_user: User = Depends(get_current_user)):
#     # FastAPI calls get_current_user() automatically
#     # If it raises an exception, my_endpoint never runs
#     # If it succeeds, current_user is passed to my_endpoint
#
# THIS IS THE AUTHENTICATION MIDDLEWARE CONCEPT IN FASTAPI.
# It's cleaner and more testable than traditional middleware.

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import JWTError
import logging

from app.db.database import get_db
from app.models.user import User, UserRole, UserStatus
from app.core.security import decode_token
from app.core.config import settings

logger = logging.getLogger(__name__)

# HTTPBearer extracts the JWT token from the Authorization header
# It expects: Authorization: Bearer <token>
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Dependency: Extract and validate the current user from JWT token.
    
    This is used in every protected endpoint.
    
    Flow:
    1. Extract Bearer token from Authorization header
    2. Decode and validate the JWT
    3. Extract user ID from token payload
    4. Load user from database
    5. Check user is active and not suspended
    6. Return the user object
    
    If any step fails, raise 401 Unauthorized.
    
    Usage:
        @router.get("/me")
        async def get_me(current_user: User = Depends(get_current_user)):
            return current_user
    """
    # Create a reusable exception for authentication failures
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials. Please log in again.",
        headers={"WWW-Authenticate": "Bearer"},  # Tell client how to authenticate
    )
    
    try:
        # Step 1: Decode the JWT token
        token = credentials.credentials
        payload = decode_token(token)
        
        # Step 2: Verify this is an access token (not refresh token)
        if payload.get("type") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type. Please use access token."
            )
        
        # Step 3: Extract user ID from token payload
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
            
    except JWTError as e:
        # JWT library raises JWTError if token is expired or invalid
        logger.warning(f"JWT validation failed: {e}")
        raise credentials_exception
    
    # Step 4: Load user from database
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found. Account may have been deleted."
        )
    
    # Step 5: Check if account is active
    if user.status == UserStatus.SUSPENDED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account has been suspended. Contact support."
        )
    
    if user.status == UserStatus.INACTIVE or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive."
        )
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Dependency: Ensure user is active.
    Builds on get_current_user for an extra active check.
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user account"
        )
    return current_user


# ============================================================
# ROLE-BASED ACCESS CONTROL (RBAC) DEPENDENCIES
# ============================================================
# These are "dependency factories" - functions that RETURN a dependency.
# require_roles([UserRole.ADMIN, UserRole.HR]) returns a dependency function.

def require_roles(allowed_roles: list[UserRole]):
    """
    Factory function that creates a role-checking dependency.
    
    Usage:
        @router.delete("/users/{id}")
        async def delete_user(
            current_user: User = Depends(require_roles([UserRole.ADMIN]))
        ):
            # Only admins can reach this code
    
    Args:
        allowed_roles: List of roles that are permitted to access the endpoint
    
    Returns:
        A dependency function that checks user's role
    """
    async def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[r.value for r in allowed_roles]}"
            )
        return current_user
    
    return role_checker


# ============================================================
# CONVENIENCE DEPENDENCIES
# ============================================================
# Pre-built dependencies for common role requirements

def get_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """Only Admin and Super Admin can access."""
    if current_user.role not in [UserRole.ADMIN, UserRole.SUPER_ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def get_manager_or_above(current_user: User = Depends(get_current_user)) -> User:
    """Managers, HR, Admin, and Super Admin can access."""
    allowed = [UserRole.MANAGER, UserRole.HR, UserRole.ADMIN, UserRole.SUPER_ADMIN]
    if current_user.role not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Manager or higher access required"
        )
    return current_user


def get_hr_or_above(current_user: User = Depends(get_current_user)) -> User:
    """HR, Admin, and Super Admin can access."""
    allowed = [UserRole.HR, UserRole.ADMIN, UserRole.SUPER_ADMIN]
    if current_user.role not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="HR or higher access required"
        )
    return current_user


def get_finance_user(current_user: User = Depends(get_current_user)) -> User:
    """Accountants, Managers, and Admin can access finance."""
    allowed = [UserRole.ACCOUNTANT, UserRole.MANAGER, UserRole.ADMIN, UserRole.SUPER_ADMIN]
    if current_user.role not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Finance access required"
        )
    return current_user
