# ============================================================
# app/core/security.py - Authentication & Security Utilities
# ============================================================
# This file handles all security-related operations:
# 1. Password hashing (never store plain text passwords!)
# 2. JWT token creation (for stateless authentication)
# 3. JWT token verification (validate incoming requests)
#
# HOW JWT AUTHENTICATION WORKS:
# 1. User sends username + password to /api/v1/auth/login
# 2. Server verifies password, creates a signed JWT token
# 3. Client stores the token (usually in localStorage or cookies)
# 4. Client sends token in every request: Authorization: Bearer <token>
# 5. Server verifies the token signature on each request
# 6. If valid, server processes the request; if not, returns 401

from datetime import datetime, timedelta
from typing import Any, Optional, Union
from jose import jwt, JWTError              # JWT library
from passlib.context import CryptContext    # Password hashing
from app.core.config import settings


# ============================================================
# PASSWORD HASHING SETUP
# ============================================================
# bcrypt is the industry standard for password hashing.
# It's slow BY DESIGN (makes brute-force attacks harder).
# "deprecated='auto'" automatically upgrades old hash schemes.

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Check if a plain text password matches the stored hashed password.
    
    Args:
        plain_password: The password the user typed in the login form
        hashed_password: The bcrypt hash stored in the database
    
    Returns:
        True if password matches, False otherwise
    
    Why bcrypt verify instead of just hashing and comparing?
    Because bcrypt includes a random 'salt' in the hash, so the same
    password produces different hashes each time. verify() handles this.
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a plain text password for safe storage in the database.
    
    Args:
        password: The plain text password to hash
    
    Returns:
        A bcrypt hash string (safe to store in database)
    
    Example:
        hash = get_password_hash("MyPassword123!")
        # Returns something like: $2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36...
    """
    return pwd_context.hash(password)


# ============================================================
# JWT TOKEN FUNCTIONS
# ============================================================

def create_access_token(
    subject: Union[str, Any],  # Usually the user ID or email
    expires_delta: Optional[timedelta] = None,
    extra_claims: Optional[dict] = None
) -> str:
    """
    Create a short-lived JWT access token.
    
    Access tokens are used for API authentication.
    They expire quickly (30 min) to limit damage if stolen.
    
    Args:
        subject: The main identifier (user ID)
        expires_delta: Custom expiry time (uses settings default if None)
        extra_claims: Additional data to include in the token (e.g., role)
    
    Returns:
        A signed JWT token string
    
    Token structure (decoded):
    {
        "sub": "user-uuid",    # Subject (user identifier)
        "exp": 1699999999,     # Expiry timestamp
        "type": "access",      # Token type
        "role": "admin"        # Extra claim example
    }
    """
    # Set expiry time
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    # Build the token payload (claims)
    to_encode = {
        "sub": str(subject),   # Subject: who this token belongs to
        "exp": expire,          # Expiry: when this token becomes invalid
        "type": "access",       # Token type identifier
        "iat": datetime.utcnow() # Issued at: when token was created
    }
    
    # Add any extra data (like user role for RBAC)
    if extra_claims:
        to_encode.update(extra_claims)
    
    # Sign and encode the token
    # The SECRET_KEY ensures only our server can create valid tokens
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(subject: Union[str, Any]) -> str:
    """
    Create a long-lived JWT refresh token.
    
    Refresh tokens are used to get new access tokens without re-login.
    They last longer (7 days) but can only be used to get new access tokens.
    
    FLOW:
    1. Access token expires (after 30 min)
    2. Frontend sends refresh token to /api/v1/auth/refresh
    3. Server validates refresh token and issues new access token
    4. User stays logged in without needing to re-enter password
    
    Args:
        subject: The user identifier
    
    Returns:
        A signed JWT refresh token string
    """
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "type": "refresh",      # Different type than access token
        "iat": datetime.utcnow()
    }
    
    return jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )


def decode_token(token: str) -> dict:
    """
    Decode and verify a JWT token.
    
    This function:
    1. Verifies the token signature (wasn't tampered with)
    2. Checks expiry (hasn't expired)
    3. Returns the token payload (claims)
    
    Args:
        token: The JWT token string from the Authorization header
    
    Returns:
        The decoded token payload as a dictionary
    
    Raises:
        JWTError: If token is invalid or expired
    """
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )
    return payload


def create_password_reset_token(email: str) -> str:
    """
    Create a short-lived token for password reset emails.
    
    Args:
        email: The user's email address
    
    Returns:
        A JWT token valid for 1 hour, embedded in a reset link
    """
    expire = datetime.utcnow() + timedelta(hours=1)
    
    to_encode = {
        "sub": email,
        "exp": expire,
        "type": "password_reset"
    }
    
    return jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )


def verify_password_reset_token(token: str) -> Optional[str]:
    """
    Verify a password reset token and extract the email.
    
    Args:
        token: The reset token from the email link
    
    Returns:
        The email address if token is valid, None otherwise
    """
    try:
        payload = decode_token(token)
        # Make sure this is actually a password reset token
        if payload.get("type") != "password_reset":
            return None
        return payload.get("sub")  # Return the email
    except JWTError:
        return None
