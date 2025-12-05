# app/models/role_permission.py
from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.database.db import Base


class RolePermission(Base):
    """
    Mapped association class for the many-to-many relationship
    between Role and Permission.
    This is REQUIRED when you want to do:
        db.add(RolePermission(role_id=..., permission_id=...))
    """
    __tablename__ = "role_permissions"

    id = Column(Integer, primary_key=True, index=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), nullable=False)
    permission_id = Column(Integer, ForeignKey("permissions.id", ondelete="CASCADE"), nullable=False)

    