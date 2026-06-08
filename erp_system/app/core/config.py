# ============================================================
# app/core/config.py - Application Configuration Management
# ============================================================
# This file centralizes ALL configuration settings for the ERP system.
# We use Pydantic's BaseSettings to automatically read values from
# environment variables (.env file). This is a best practice for
# cloud-native applications (12-Factor App methodology).

from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl, validator
from typing import List, Optional, Union
from functools import lru_cache  # Cache the settings object (singleton pattern)
import os


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Using Pydantic BaseSettings means:
    1. Values are automatically read from .env file
    2. Type validation is automatic
    3. Default values are provided where safe
    4. Sensitive values stay out of source code
    """
    
    # --- Application Info ---
    APP_NAME: str = "Enterprise ERP System"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "change-this-in-production"
    
    # --- API Settings ---
    API_V1_PREFIX: str = "/api/v1"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 4
    
    # --- CORS (Cross-Origin Resource Sharing) ---
    # Which frontend domains can call this API
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost",
        "http://localhost:3000",   # React dev server
        "http://localhost:8080",   # Vue dev server
        "http://localhost:4200",   # Angular dev server
    ]
    
    # --- Database ---
    DATABASE_URL: str = "+asyncpg://Mahapostgresqldeva:Root@localhost:5432/erp_db"
    DATABASE_URL_SYNC: str = "postgresql://Mahapostgresqldeva:Root@localhost:5432/erp_db"
    DB_POOL_SIZE: int = 10         # Number of persistent connections
    DB_MAX_OVERFLOW: int = 20      # Extra connections when pool is full
    DB_POOL_TIMEOUT: int = 30      # Seconds to wait for a connection
    
    # --- Redis Cache ---
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_TTL: int = 3600          # Default cache time: 1 hour
    
    # --- JWT Authentication ---
    JWT_SECRET_KEY: str = "jwt-secret-change-this"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # --- Email ---
    MAIL_USERNAME: Optional[str] = None
    MAIL_PASSWORD: Optional[str] = None
    MAIL_FROM: Optional[str] = None
    MAIL_PORT: int = 587
    MAIL_SERVER: Optional[str] = None
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    
    # --- AWS S3 ---
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    AWS_S3_BUCKET: Optional[str] = None
    
    # --- Celery ---
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # --- Rate Limiting ---
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60
    
    # --- Pagination ---
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    # --- Logging ---
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/erp_system.log"
    
    # --- First Admin User ---
    FIRST_ADMIN_EMAIL: str = "admin@company.com"
    FIRST_ADMIN_PASSWORD: str = "Admin@123!"
    FIRST_ADMIN_NAME: str = "System Administrator"
    
    class Config:
        """
        Pydantic configuration.
        env_file tells Pydantic to read from .env file.
        case_sensitive=False allows ENV_VAR and env_var to match.
        """
        env_file = ".env"
        case_sensitive = False
        extra = "allow"  # Allow extra fields from .env


@lru_cache()
def get_settings() -> Settings:
    """
    Return cached settings instance.
    
    @lru_cache() ensures we only create the Settings object ONCE
    and reuse it across the entire application. This is the Singleton pattern.
    It also means .env is only read once at startup (efficient).
    
    Usage in FastAPI:
        from app.core.config import get_settings
        settings = get_settings()
    """
    return Settings()


# Create a global settings instance for easy import
# Usage: from app.core.config import settings
settings = get_settings()
