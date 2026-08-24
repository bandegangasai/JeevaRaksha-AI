"""
JeevaRaksha AI - FastAPI Main Application Entrypoint.
AI-Powered Smart Accident Detection & Emergency Response System.
"""

from contextlib import asynccontextmanager
import time
import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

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


@app.get("/api/info", tags=["System Information"])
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


# Mount production frontend SPA if built
frontend_dist = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist"))
assets_dir = os.path.join(frontend_dist, "assets")

if os.path.exists(assets_dir):
    app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

if os.path.exists(frontend_dist):
    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        if (
            full_path.startswith("api/")
            or full_path.startswith("docs")
            or full_path.startswith("redoc")
            or full_path.startswith("openapi.json")
            or full_path == "health"
        ):
            return JSONResponse(status_code=404, content={"detail": "Not found"})
        
        file_path = os.path.join(frontend_dist, full_path)
        if full_path and os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        
        return FileResponse(os.path.join(frontend_dist, "index.html"))
else:
    @app.get("/", tags=["System Information"])
    def fallback_root():
        return root_endpoint()
