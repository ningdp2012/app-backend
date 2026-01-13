from fastapi import Request, HTTPException, status
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.models import Tenant


async def verify_api_key(request: Request):
    """Middleware to validate X-API-Key header and attach tenant to request state"""
    api_key = request.headers.get("X-API-Key")

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-API-Key header is required"
        )

    # Get tenant from database
    db: Session = SessionLocal()
    try:
        tenant = db.query(Tenant).filter(
            Tenant.api_key == api_key,
            Tenant.is_active == True
        ).first()

        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API key"
            )

        # Attach tenant to request state
        request.state.tenant = tenant
        request.state.tenant_id = tenant.id

    finally:
        db.close()


def get_tenant(request: Request) -> Tenant:
    """Dependency to get current tenant from request state"""
    if not hasattr(request.state, "tenant"):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Tenant context not found"
        )
    return request.state.tenant


def get_tenant_id(request: Request) -> int:
    """Dependency to get current tenant ID from request state"""
    if not hasattr(request.state, "tenant_id"):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Tenant context not found"
        )
    return request.state.tenant_id
