# ============================================================
# app/models/base.py - Base Model with Common Fields
# ============================================================
# Every database table in our ERP system will inherit from this
# BaseModel class. It provides common fields that appear in
# almost every enterprise table:
# - id: Unique identifier (UUID instead of integer for security)
# - created_at: When was this record created
# - updated_at: When was this record last modified
# - is_active: Soft delete (mark as inactive instead of deleting)
#
# WHY UUID instead of auto-increment integers?
# - UUIDs don't reveal business information (e.g., "you are customer #1005")
# - Safe to generate on the client side without DB round-trip
# - Better for distributed systems (no ID conflicts)
# - Harder for attackers to guess/enumerate records

import uuid
from datetime import datetime
from sqlalchemy import Column, DateTime, Boolean, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.database import Base


class BaseModel(Base):
    """
    Abstract base model with common enterprise fields.
    
    'abstract = True' means this class itself won't create a database table.
    Only its subclasses (User, Product, etc.) will create actual tables.
    
    This is the DRY principle (Don't Repeat Yourself) - define common
    fields once here instead of in every model.
    """
    
    # SQLAlchemy needs this to know this is an abstract base class
    __abstract__ = True
    
    # --- Primary Key ---
    # UUID is more secure than auto-incrementing integers for public APIs
    # server_default generates the UUID in the database (not Python) for consistency
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,        # Generate UUID in Python as fallback
        index=True,                # Add database index for faster lookups
        comment="Unique identifier for this record"
    )
    
    # --- Audit Timestamps ---
    # 'server_default=func.now()' uses the DATABASE server's time, not Python's.
    # This is more reliable in distributed systems (multiple app servers).
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),  # Set automatically when record is created
        nullable=False,
        comment="Timestamp when this record was created"
    )
    
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),        # Automatically update when record changes
        nullable=False,
        comment="Timestamp when this record was last updated"
    )
    
    # --- Soft Delete ---
    # Instead of actually deleting records (which loses audit history),
    # we set is_active=False. This is called "soft delete".
    # Benefits: Keep history, can restore records, better for auditing.
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        index=True,               # Index because we always filter by is_active
        comment="False means this record is soft-deleted"
    )
    
    # --- Created/Updated By ---
    # Track which user made changes (for audit purposes)
    created_by = Column(
        String(36),               # UUID as string
        nullable=True,
        comment="UUID of the user who created this record"
    )
    
    updated_by = Column(
        String(36),
        nullable=True,
        comment="UUID of the user who last updated this record"
    )
    
    def to_dict(self) -> dict:
        """
        Convert model instance to dictionary.
        Useful for debugging and logging.
        """
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<{self.__class__.__name__}(id={self.id})>"
