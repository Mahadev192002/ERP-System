# ============================================================
# app/main.py - FastAPI Application Entry Point
# ============================================================
# This is the STARTING POINT of the entire ERP backend.
# When you run "uvicorn app.main:app", Python:
# 1. Imports this file
# 2. Creates the FastAPI 'app' object
# 3. Starts listening for HTTP requests
#
# Think of this like the __main__ block for a web server.
    
import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.api.v1.router import api_router
from app.middleware.logging_middleware import RequestLoggingMiddleware

# ============================================================
# LOGGING SETUP
# ============================================================
# Configure Python's built-in logging system
# In production, you'd use structured JSON logging

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),               # Print to console
        logging.FileHandler(settings.LOG_FILE) # Save to file
    ]
)
logger = logging.getLogger(__name__)


# ============================================================
# APPLICATION LIFESPAN (Startup & Shutdown)
# ============================================================
# @asynccontextmanager means code before 'yield' runs on startup,
# code after 'yield' runs on shutdown.
# This is where we initialize DB connections, Redis, etc.

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    Runs setup code before the server starts and cleanup when it stops.
    """
    # ---- STARTUP ----
    logger.info(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"   Environment: {settings.APP_ENV}")
    logger.info(f"   Debug mode: {settings.DEBUG}")
    
    # Initialize database tables
    try:
        from app.db.database import init_db
        await init_db()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
    
    # Create default admin user if it doesn't exist
    try:
        await create_default_admin()
        logger.info("✅ Default admin user ready")
    except Exception as e:
        logger.warning(f"Admin user setup: {e}")
    
    logger.info(f"✅ ERP System is ready! API docs at /docs")
    
    yield  # Server runs here
    
    # ---- SHUTDOWN ----
    logger.info("👋 Shutting down ERP System...")


async def create_default_admin():
    """
    Create the first admin user if no users exist.
    This bootstraps the system so you can always log in.
    Credentials come from .env file.
    """
    from app.db.database import AsyncSessionLocal
    from app.models.user import User, UserRole, UserStatus
    from app.core.security import get_password_hash
    from sqlalchemy import select
    
    async with AsyncSessionLocal() as db:
        # Check if any admin exists
        result = await db.execute(
            select(User).where(User.role == UserRole.ADMIN).limit(1)
        )
        if result.scalar_one_or_none():
            return  # Admin already exists, nothing to do
        
        # Create default admin
        admin = User(
            email=settings.FIRST_ADMIN_EMAIL,
            hashed_password=get_password_hash(settings.FIRST_ADMIN_PASSWORD),
            first_name=settings.FIRST_ADMIN_NAME.split()[0],
            last_name=" ".join(settings.FIRST_ADMIN_NAME.split()[1:]) or "Admin",
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
            is_verified=True
        )
        db.add(admin)
        await db.commit()
        logger.info(f"✅ Default admin created: {settings.FIRST_ADMIN_EMAIL}")


# ============================================================
# CREATE FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title=settings.APP_NAME,
    description="""
## 🏢 Enterprise ERP System API

A production-grade ERP (Enterprise Resource Planning) system built with **FastAPI** + **PostgreSQL**.

### Modules Available:
- 🔐 **Authentication** - JWT-based login, RBAC
- 👥 **Users** - User management with role-based access  
- 📦 **Inventory** - Products, stock tracking, warehouses, suppliers
- 👔 **HR** - Employees, attendance, leaves, payroll
- 💰 **Finance** - Expenses, invoices, revenue tracking
- 🛒 **Orders** - Customer orders, payments tracking
- 📊 **Dashboard** - KPIs, analytics, reports

### How to Use:
1. Login at `/api/v1/auth/login` to get your JWT token
2. Click **Authorize** (🔒) and enter: `Bearer <your_token>`
3. All endpoints will now use your authentication

### Default Login:
- Email: `admin@company.com`
- Password: `Admin@123!`
    """,
    version=settings.APP_VERSION,
    docs_url="/docs",           # Swagger UI
    redoc_url="/redoc",         # ReDoc UI  
    openapi_url="/openapi.json",
    lifespan=lifespan           # Register startup/shutdown handler
)


# ============================================================
# MIDDLEWARE SETUP
# ============================================================
# Middleware runs on EVERY request in the order added.
# Think of it like layers of an onion around your endpoints.

# 1. CORS - Allow frontend apps to call this API
# Without this, browsers block requests from different origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS + ["*"],  # In prod: specify exact domains
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
    allow_headers=["*"],
)

# 2. Request Logging - Log all requests for monitoring
app.add_middleware(RequestLoggingMiddleware)


# ============================================================
# GLOBAL EXCEPTION HANDLERS
# ============================================================
# These catch unhandled exceptions and return proper JSON responses
# instead of raw Python error messages.

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all exception handler - prevents exposing stack traces."""
    logger.error(f"Unhandled exception on {request.method} {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal server error occurred. Please try again.",
            "path": str(request.url.path)
        }
    )


# ============================================================
# REGISTER API ROUTES
# ============================================================
# All API routes under /api/v1/
# Example: /api/v1/auth/login, /api/v1/inventory/products

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


# ============================================================
# HEALTH CHECK ENDPOINT
# ============================================================
# Used by load balancers and monitoring tools to check if the
# service is alive and responding.

@app.get("/health", tags=["System"], summary="Health check")
async def health_check():
    """
    Simple health check endpoint.
    Returns 200 if the service is running.
    Used by Docker health checks, Kubernetes liveness probes, etc.
    """
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV
    }


@app.get("/", tags=["System"], summary="API root")
async def root():
    """API root - redirects to documentation."""
    return {
        "message": f"Welcome to {settings.APP_NAME} API",
        "version": settings.APP_VERSION,
        "documentation": "/docs",
        "health": "/health"
    }
