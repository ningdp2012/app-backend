from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Tenant
from app.schemas.schemas import TenantCreate, TenantResponse

router = APIRouter(prefix="/api/admin/tenants", tags=["Admin - Tenants"])


@router.post("", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
def create_tenant(tenant: TenantCreate, db: Session = Depends(get_db)):
    """Create a new tenant/app - ADMIN ONLY (add auth later)"""

    # Check if package name already exists
    existing_tenant = db.query(Tenant).filter(
        Tenant.package_name == tenant.package_name
    ).first()

    if existing_tenant:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Package name already exists"
        )

    # Generate API key
    api_key = Tenant.generate_api_key()

    db_tenant = Tenant(
        app_name=tenant.app_name,
        package_name=tenant.package_name,
        api_key=api_key
    )

    db.add(db_tenant)
    db.commit()
    db.refresh(db_tenant)

    return db_tenant


@router.get("", response_model=List[TenantResponse])
def list_tenants(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """List all tenants - ADMIN ONLY (add auth later)"""
    tenants = db.query(Tenant).offset(skip).limit(limit).all()
    return tenants


@router.get("/{tenant_id}", response_model=TenantResponse)
def get_tenant(tenant_id: int, db: Session = Depends(get_db)):
    """Get tenant details - ADMIN ONLY (add auth later)"""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()

    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )

    return tenant


@router.post("/{tenant_id}/regenerate-key", response_model=TenantResponse)
def regenerate_api_key(tenant_id: int, db: Session = Depends(get_db)):
    """Regenerate API key for a tenant - ADMIN ONLY (add auth later)"""
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()

    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )

    tenant.api_key = Tenant.generate_api_key()
    db.commit()
    db.refresh(tenant)

    return tenant
