from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr


# Tenant Schemas
class TenantBase(BaseModel):
    app_name: str
    package_name: str


class TenantCreate(TenantBase):
    pass


class TenantResponse(TenantBase):
    id: int
    api_key: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None


class UserResponse(UserBase):
    id: int
    tenant_id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[int] = None
    tenant_id: Optional[int] = None
