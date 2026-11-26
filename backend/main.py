"""
ResearchMate AI - FastAPI Backend Application

This is the main entry point for the backend API. It sets up:
- FastAPI application with CORS
- Database initialization
- API routes
- Error handling
- Health monitoring

Educational Note: This backend is structured to support AI/ML services
that will be added in later stages. The architecture separates concerns
to make the AI pipeline transparent and maintainable.
"""

import sys
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from config import settings
from database import init_db
from routes import health


# Python version check
# This project requires Python 3.11 or 3.12 (never 3.13) for ML library compatibility
def check_python_version():
    """
    Verify Python version is within supported range.
    
    WHY: Some ML libraries (especially older versions of torch and transformers)
    have compatibility issues with Python 3.13. We require 3.11 or 3.12.
    """
    version = sys.version_info
    if version.major != 3 or version.minor not in [11, 12]:
        raise RuntimeError(
            f"❌ Python {version.major}.{version.minor} is not supported.\n"
            f"This project requires Python 3.11 or 3.12 (never 3.13).\n"
            f"Please create a new virtual environment with a supported version:\n"
            f"  py -3.11 -m venv .venv\n"
            f"  .venv\\Scripts\\activate.bat"
        )
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected (supported)")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup and shutdown events:
    - Startup: Check Python version, initialize database
    - Shutdown: Cleanup if needed
    """
    # Startup
    print(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    check_python_version()
    init_db()
    print(f"✅ Database initialized")
    print(f"🌍 Environment: {settings.environment}")
    
    yield
    
    # Shutdown
    print(f"👋 Shutting down {settings.app_name}")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="An AI/ML learning application for document processing, embeddings, and RAG",
    lifespan=lifespan
)

# Configure CORS
# This allows the frontend (running on a different port) to make API requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
# As we add more features, we'll include additional routers here
app.include_router(health.router, prefix=settings.api_prefix, tags=["Health"])

# Stage 2: Document management
from routes import documents
app.include_router(documents.router, prefix=settings.api_prefix, tags=["Documents"])

# Stage 3: Embeddings inspection
from routes import embeddings
app.include_router(embeddings.router, prefix=settings.api_prefix, tags=["Embeddings"])

# Stage 4: Semantic search
from routes import search
app.include_router(search.router, prefix=settings.api_prefix, tags=["Search"])


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Catch-all exception handler for unhandled errors.
    
    In development, this provides detailed error information.
    In production, you would want to log the full error but return
    a sanitized message to the client.
    """
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.environment == "development" else "An error occurred",
            "type": type(exc).__name__
        }
    )


# Root endpoint
@app.get("/")
async def root():
    """
    Root endpoint providing API information.
    """
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs",
        "health": f"{settings.api_prefix}/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "development"
    )
