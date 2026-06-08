# ============================================================
# app/api/v1/endpoints/auth.py - Authentication API Routes
# ============================================================
# These are the HTTP endpoints for authentication.
# Each function is mapped to a URL path and HTTP method.
#
# API FLOW (Login Example):
# 1. POST /api/v1/auth/login with email + password
# 2. FastAPI validates the request body using LoginRequest schema
# 3. Route calls AuthService.login()
# 4. Service verifies credentials and creates JWT tokens
# 5. Route returns TokenResponse with tokens + user info

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.services.auth_service import AuthService
from app.schemas.user import (
    UserCreate, LoginRequest, TokenResponse, RefreshTokenRequest,
    PasswordChangeRequest, ForgotPasswordRequest, ResetPasswordRequest,
    UserResponse, MessageResponse
)
from app.core.dependencies import get_current_user
from app.models.user import User

# APIRouter groups related endpoints together
# prefix="/auth" means all routes here start with /api/v1/auth/
router = APIRouter(prefix="/auth", tags=["🔐 Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED,
             summary="Register a new user",
             description="Create a new user account. Returns the created user (without password).")
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """
    Register a new user.
    
    - **email**: Valid email address (will be used for login)
    - **password**: Min 8 chars, must have uppercase + digit
    - **first_name**: User's first name
    - **last_name**: User's last name
    - **role**: User role (default: employee)
    """
    auth_service = AuthService(db)
    user = await auth_service.register_user(user_data)
    await db.commit()
    return user


@router.post("/login", response_model=TokenResponse, summary="Login",
             description="Authenticate and receive JWT access + refresh tokens.")
async def login(login_data: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    """
    Login with email and password.
    
    Returns:
    - **access_token**: Short-lived token (30 min) for API calls
    - **refresh_token**: Long-lived token (7 days) to get new access tokens
    - **user**: Logged-in user details
    
    Use the access_token in all subsequent requests:
    `Authorization: Bearer <access_token>`
    """
    auth_service = AuthService(db)
    result = await auth_service.login(login_data)
    await db.commit()
    return result


@router.post("/refresh", summary="Refresh access token",
             description="Get a new access token using your refresh token.")
async def refresh_token(token_data: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    """
    Get a new access token without logging in again.
    Call this when you get a 401 Unauthorized response.
    """
    auth_service = AuthService(db)
    result = await auth_service.refresh_access_token(token_data.refresh_token)
    return result


@router.get("/me", response_model=UserResponse, summary="Get current user",
            description="Get the profile of the currently authenticated user.")
async def get_me(current_user: User = Depends(get_current_user)):
    """Returns the profile of the authenticated user."""
    return current_user


@router.put("/change-password", response_model=MessageResponse, summary="Change password")
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Change password. Requires current password for verification."""
    auth_service = AuthService(db)
    await auth_service.change_password(
        str(current_user.id),
        password_data.current_password,
        password_data.new_password
    )
    await db.commit()
    return {"message": "Password changed successfully", "success": True}


@router.post("/forgot-password", response_model=MessageResponse, summary="Forgot password")
async def forgot_password(data: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    """
    Initiate password reset. Sends a reset link to the email.
    (In this demo, the token is returned in the response for testing.)
    """
    auth_service = AuthService(db)
    token = await auth_service.forgot_password(data.email)
    await db.commit()
    # In production: send email with reset link. For demo, return token.
    return {
        "message": "If the email exists, a reset link has been sent.",
        "success": True
    }


@router.post("/reset-password", response_model=MessageResponse, summary="Reset password")
async def reset_password(data: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    """Reset password using the token from the forgot-password email."""
    auth_service = AuthService(db)
    await auth_service.reset_password(data.token, data.new_password)
    await db.commit()
    return {"message": "Password reset successfully. Please login.", "success": True}
