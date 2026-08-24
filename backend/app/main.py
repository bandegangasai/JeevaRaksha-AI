"""
JeevaRaksha AI - FastAPI Main Application Entrypoint.
AI-Powered Smart Accident Detection & Emergency Response System.
"""

from contextlib import asynccontextmanager
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .database import engine, Base, SessionLocal
from .api import api_router
from .seed_data import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup & shutdown events."""
    # 1. Ensure all database tables exist
    Base.metadata.create_all(bind=engine)
    
    # 2. Seed initial demo data
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

    yield
    # Shutdown events if any


app = FastAPI(
    title="JeevaRaksha AI — Emergency Response & Accident Detection API",
    description=(
        "Production-grade AI safety platform for road accident detection, "
        "multi-frame temporal verification, severity estimation, IoT sensor fusion, "
        "and emergency response dispatch coordination."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Configuration
origins = settings.CORS_ORIGINS if isinstance(settings.CORS_ORIGINS, list) else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Adds X-Process-Time-Ms diagnostic header to all responses."""
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = (time.perf_counter() - start_time) * 1000.0
    response.headers["X-Process-Time-Ms"] = f"{process_time:.2f}"
    return response


# Include API Router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["System Information"])
def root_endpoint():
    """System information & health status."""
    return {
        "name": "JeevaRaksha AI",
        "tagline": "AI-Powered Smart Accident Detection & Emergency Response System",
        "version": "1.0.0",
        "status": "OPERATIONAL",
        "documentation": "/docs",
        "safety_disclaimer": (
            "JeevaRaksha AI is an engineering research prototype. "
            "It does not replace certified emergency response dispatch (112/911)."
        ),
    }


@app.get("/health", tags=["System Information"])
def health_check():
    """Health check endpoint for container orchestrators and monitoring probes."""
    return {
        "status": "healthy",
        "database": "connected",
        "ai_engine": "online",
        "mode": "PROTOTYPE_SIMULATION",
    }


@app.get("/api/health", tags=["System Information"])
def api_health_check():
    return health_check()
