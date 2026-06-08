# ============================================================
# app/services/auth_service.py - Authentication Business Logic
# ============================================================
# The Service Layer contains the BUSINESS LOGIC.
# It sits between the API routes (HTTP layer) and the database layer.
#
# CLEAN ARCHITECTURE LAYERS:
# API Route → Service → Repository → Database
#
# Services don't know about HTTP (no Request/Response objects).
# This makes them easy to test and reuse.

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from fastapi import HTTPException, status
from datetime import datetime, timedelta
import logging
import uuid

from app.models.user import User, UserRole, UserStatus
from app.core.security import (
    verify_password, get_password_hash,
    create_access_token, create_refresh_token, decode_token,
    create_password_reset_token, verify_password_reset_token
)
from app.core.config import settings
from app.schemas.user import UserCreate, LoginRequest, TokenResponse, UserResponse

logger = logging.getLogger(__name__)


class AuthService:
    """
    Authentication service - handles login, logout, token management.
    
    All methods are async because they make database calls.
    Using a class allows easy dependency injection and testing.
    """
    
    def __init__(self, db: AsyncSession):
        """
        Initialize with database session.
        The session is injected by FastAPI's dependency injection.
        """
        self.db = db
    
    async def register_user(self, user_data: UserCreate) -> User:
        """
        Register a new user account.
        
        Steps:
        1. Check email isn't already taken
        2. Hash the password (never store plain text!)
        3. Create user record in database
        4. Return the new user
        
        Args:
            user_data: Validated user registration data
        
        Returns:
            The newly created User object
        
        Raises:
            HTTPException 409: If email already exists
        """
        # Step 1: Check for duplicate email
        existing_user = await self.get_user_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"An account with email {user_data.email} already exists"
            )
        
        # Step 2: Hash the password
        hashed_password = get_password_hash(user_data.password)
        
        # Step 3: Create the user
        new_user = User(
            email=user_data.email.lower(),  # Normalize email to lowercase
            hashed_password=hashed_password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            phone=user_data.phone,
            role=user_data.role,
            tenant_id=user_data.tenant_id,
            status=UserStatus.ACTIVE,
            # Generate email verification token
            email_verification_token=str(uuid.uuid4())
        )
        
        self.db.add(new_user)
        await self.db.flush()  # Get the ID without committing
        
        logger.info(f"New user registered: {new_user.email} (role: {new_user.role})")
        
        return new_user
    
    async def login(self, login_data: LoginRequest) -> dict:
        """
        Authenticate user and generate JWT tokens.
        
        Returns:
            dict with access_token, refresh_token, and user info
        
        Raises:
            HTTPException 401: If credentials are wrong
            HTTPException 403: If account is suspended/inactive
        """
        # Find user by email
        user = await self.get_user_by_email(login_data.email)
        
        # Validate credentials (same error for both wrong email and wrong password
        # to prevent email enumeration attacks)
        if not user or not verify_password(login_data.password, user.hashed_password):
            # Increment failed attempts if user exists
            if user:
                user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
                # Auto-suspend after 5 failed attempts
                if user.failed_login_attempts >= 5:
                    user.status = UserStatus.SUSPENDED
                    logger.warning(f"Account suspended due to too many failed logins: {login_data.email}")
                await self.db.flush()
            
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"}
            )
        
        # Check account status
        if user.status == UserStatus.SUSPENDED:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account has been suspended. Contact support@company.com"
            )
        
        if user.status == UserStatus.INACTIVE:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your account is inactive. Contact your administrator."
            )
        
        # Reset failed login counter on success
        user.failed_login_attempts = 0
        user.last_login = datetime.utcnow()
        await self.db.flush()
        
        # Create JWT tokens
        # Include role in token so we can do role checks without a DB lookup
        token_data = {
            "role": user.role.value,
            "tenant_id": user.tenant_id
        }
        
        access_token = create_access_token(
            subject=str(user.id),
            extra_claims=token_data
        )
        refresh_token = create_refresh_token(subject=str(user.id))
        
        logger.info(f"User logged in: {user.email}")
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": user
        }
    
    async def refresh_access_token(self, refresh_token: str) -> dict:
        """
        Generate a new access token from a valid refresh token.
        
        This allows users to stay logged in without re-entering credentials.
        """
        from jose import JWTError
        
        try:
            payload = decode_token(refresh_token)
            
            # Ensure this is a refresh token
            if payload.get("type") != "refresh":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token type"
                )
            
            user_id = payload.get("sub")
            
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token"
            )
        
        # Load user to get latest role (in case it changed)
        user = await self.get_user_by_id(user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Issue new access token
        new_access_token = create_access_token(
            subject=str(user.id),
            extra_claims={"role": user.role.value, "tenant_id": user.tenant_id}
        )
        
        return {
            "access_token": new_access_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
        }
    
    async def change_password(self, user_id: str, current_password: str, new_password: str) -> bool:
        """
        Change password for an authenticated user.
        Requires the current password to prevent unauthorized changes.
        """
        user = await self.get_user_by_id(user_id)
        
        if not verify_password(current_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )
        
        user.hashed_password = get_password_hash(new_password)
        await self.db.flush()
        
        logger.info(f"Password changed for user: {user.email}")
        return True
    
    async def forgot_password(self, email: str) -> str:
        """
        Initiate forgot password flow.
        Returns reset token (in production, this would be sent by email).
        """
        user = await self.get_user_by_email(email)
        
        # Don't reveal if email exists or not (security)
        if not user:
            return None
        
        # Create reset token
        reset_token = create_password_reset_token(email)
        user.password_reset_token = reset_token
        user.password_reset_expires = datetime.utcnow() + timedelta(hours=1)
        
        await self.db.flush()
        
        logger.info(f"Password reset requested for: {email}")
        return reset_token
    
    async def reset_password(self, token: str, new_password: str) -> bool:
        """
        Reset password using the token from the email.
        """
        email = verify_password_reset_token(token)
        
        if not email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired password reset token"
            )
        
        user = await self.get_user_by_email(email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Update password
        user.hashed_password = get_password_hash(new_password)
        user.password_reset_token = None
        user.password_reset_expires = None
        
        await self.db.flush()
        logger.info(f"Password reset completed for: {email}")
        return True
    
    # ============================================================
    # HELPER METHODS
    # ============================================================
    
    async def get_user_by_email(self, email: str) -> User | None:
        """Find a user by their email address."""
        result = await self.db.execute(
            select(User).where(User.email == email.lower())
        )
        return result.scalar_one_or_none()
    
    async def get_user_by_id(self, user_id: str) -> User | None:
        """Find a user by their UUID."""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
