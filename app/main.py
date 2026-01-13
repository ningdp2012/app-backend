from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routes import auth, users, tenants
from app.utils.middleware import verify_api_key
from app.config import settings

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="Multi-tenant Backend API for Mobile Apps",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoints (no API key required)
@app.get("/")
def root():
    return {
        "message": "Multi-tenant Backend API",
        "version": "2.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Admin routes (no API key required - add admin auth later)
app.include_router(tenants.router)


# API key protected routes
@app.middleware("http")
async def api_key_middleware(request: Request, call_next):
    # Skip API key check for root, health, docs, and admin routes
    if request.url.path in ["/", "/health", "/docs", "/redoc", "/openapi.json"] or \
       request.url.path.startswith("/api/admin/"):
        response = await call_next(request)
        return response

    # Verify API key for all other routes
    await verify_api_key(request)
    response = await call_next(request)
    return response


# Protected app routes (require X-API-Key header)
app.include_router(auth.router)
app.include_router(users.router)
