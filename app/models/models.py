from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import secrets


class Tenant(Base):
    """Represents each of your published apps (multi-tenant isolation)"""
    __tablename__ = "tenants"

    id = Column(Integer, primary_key=True, index=True)
    app_name = Column(String, nullable=False)  # e.g., "Shopping App", "Social App"
    package_name = Column(String, unique=True, nullable=False)  # e.g., "com.example.shopping"
    api_key = Column(String, unique=True, nullable=False, index=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    users = relationship("User", back_populates="tenant", cascade="all, delete-orphan")

    @staticmethod
    def generate_api_key():
        return secrets.token_urlsafe(32)


class User(Base):
    """Users scoped per tenant/app"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    email = Column(String, index=True, nullable=False)
    username = Column(String, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="users")

    # Ensure username and email are unique per tenant, not globally
    __table_args__ = (
        UniqueConstraint('tenant_id', 'username', name='uix_tenant_username'),
        UniqueConstraint('tenant_id', 'email', name='uix_tenant_email'),
    )
