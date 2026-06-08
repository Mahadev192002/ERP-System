# app/services/audit_service.py - Audit Log Service
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app.models.user import AuditLog
import logging, json
from datetime import datetime

logger = logging.getLogger(__name__)


class AuditService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def log(
        self,
        user_id: str,
        action: str,
        resource_type: str,
        resource_id: str = None,
        old_value: dict = None,
        new_value: dict = None,
        description: str = None,
        ip_address: str = None,
        user_agent: str = None
    ):
        """Create an audit log entry."""
        try:
            log = AuditLog(
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                old_value=json.dumps(old_value, default=str) if old_value else None,
                new_value=json.dumps(new_value, default=str) if new_value else None,
                description=description,
                ip_address=ip_address,
                user_agent=user_agent
            )
            self.db.add(log)
            await self.db.flush()
        except Exception as e:
            logger.error(f"Failed to create audit log: {e}")

    async def get_logs(self, page=1, page_size=50, user_id=None, action=None, resource_type=None) -> dict:
        query = select(AuditLog)
        count_query = select(func.count(AuditLog.id))
        if user_id:
            query = query.where(AuditLog.user_id == user_id)
            count_query = count_query.where(AuditLog.user_id == user_id)
        if action:
            query = query.where(AuditLog.action == action)
            count_query = count_query.where(AuditLog.action == action)
        if resource_type:
            query = query.where(AuditLog.resource_type == resource_type)
            count_query = count_query.where(AuditLog.resource_type == resource_type)
        total = (await self.db.execute(count_query)).scalar()
        offset = (page - 1) * page_size
        result = await self.db.execute(query.order_by(AuditLog.created_at.desc()).offset(offset).limit(page_size))
        return {"total": total, "page": page, "page_size": page_size, "items": result.scalars().all()}
