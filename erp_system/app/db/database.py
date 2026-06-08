# ============================================================
# app/db/database.py - Database Connection & Session Management
# ============================================================
# This file sets up the connection to PostgreSQL using SQLAlchemy.
# SQLAlchemy is an ORM (Object-Relational Mapper) - it lets us
# work with database tables as Python classes/objects instead
# of writing raw SQL queries.
#
# WHY ASYNC?
# Using async database connections means our API can handle
# many simultaneous requests without blocking. When waiting for
# a database query, the server can process other requests instead
# of just sitting idle.

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import MetaData
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# ============================================================
# DATABASE ENGINE SETUP
# ============================================================
# The engine is the core interface to the database.
# It manages the connection pool (a set of reusable connections).
# Using a connection pool is much faster than opening a new
# database connection for every API request.

engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=settings.DB_POOL_SIZE,       # Keep N connections always open
    max_overflow=settings.DB_MAX_OVERFLOW,  # Allow N extra connections at peak load
    pool_timeout=settings.DB_POOL_TIMEOUT, # Wait this long before giving up
    pool_pre_ping=True,                    # Test connections before using them
    echo=settings.DEBUG,                   # Log SQL queries in debug mode
)


# ============================================================
# SESSION FACTORY
# ============================================================
# A "session" represents one unit of work with the database.
# Think of it like a shopping cart - you add/modify items (queries),
# then "commit" to save changes, or "rollback" to cancel.

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Don't expire objects after commit (better for APIs)
    autocommit=False,        # We control when changes are saved
    autoflush=False,         # We control when changes are sent to DB
)


# ============================================================
# BASE MODEL CLASS
# ============================================================
# All our database models (tables) will inherit from this Base class.
# SQLAlchemy uses this to track all our table definitions.

# Naming convention for database constraints (indexes, foreign keys, etc.)
# This helps Alembic generate cleaner migration files
convention = {
    "ix": "ix_%(column_0_label)s",                                  # Index
    "uq": "uq_%(table_name)s_%(column_0_name)s",                   # Unique constraint
    "ck": "ck_%(table_name)s_%(constraint_name)s",                  # Check constraint
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",  # Foreign key
    "pk": "pk_%(table_name)s"                                       # Primary key
}

metadata = MetaData(naming_convention=convention)


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy database models.
    
    Every table in our database will be a Python class that inherits
    from this Base class. SQLAlchemy will automatically create the
    corresponding table structure.
    
    Example:
        class User(Base):
            __tablename__ = "users"
            id = Column(UUID, primary_key=True)
            email = Column(String, unique=True)
    """
    metadata = metadata


# ============================================================
# DEPENDENCY INJECTION - DATABASE SESSION
# ============================================================
# FastAPI's dependency injection system allows us to automatically
# provide a database session to any API endpoint that needs it.
# The session is automatically closed after each request.

async def get_db() -> AsyncSession:
    """
    FastAPI dependency that provides a database session.
    
    Usage in endpoints:
        @router.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            # db is automatically injected, managed, and closed
            users = await db.execute(select(User))
            return users.scalars().all()
    
    The 'async with' pattern ensures the session is always closed,
    even if an exception occurs (like a database error).
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session          # Provide the session to the endpoint
            await session.commit() # Save changes if no errors
        except Exception as e:
            await session.rollback() # Undo changes if an error occurred
            logger.error(f"Database session error: {e}")
            raise
        finally:
            await session.close()  # Always close the session


async def init_db():
    """
    Initialize the database by creating all tables.
    Called once when the application starts.
    
    Note: In production, we use Alembic migrations instead of
    create_all(). This function is mainly for development/testing.
    """
    async with engine.begin() as conn:
        # Import all models so SQLAlchemy knows about them
        # This import ensures all model classes are registered with Base
        from app.models import (
            user, inventory, hr, finance, orders
        )
        
        # Create all tables that don't exist yet
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created successfully")
