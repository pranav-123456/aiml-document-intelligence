"""
Health check endpoints.

These endpoints allow monitoring the backend's operational status.
Useful for:
- Frontend connection indicator
- Load balancers and monitoring systems
- Deployment health checks
"""

import sys
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db
from config import settings

router = APIRouter()


@router.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """
    Comprehensive health check endpoint.
    
    Returns:
        - Application name and version
        - Python version (important for ML library compatibility)
        - Database connectivity status
        - Environment
        - Overall health status
    
    This endpoint is used by the frontend to display connection status.
    """
    # Check database connectivity
    db_healthy = False
    db_error = None
    try:
        db.execute(text("SELECT 1"))
        db_healthy = True
    except Exception as e:
        db_error = str(e)
    
    # Get Python version
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    
    # Overall health status
    # Healthy if database is accessible
    healthy = db_healthy
    
    return {
        "status": "healthy" if healthy else "unhealthy",
        "application": {
            "name": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment
        },
        "python": {
            "version": python_version,
            "supported": sys.version_info.minor in [11, 12]
        },
        "database": {
            "connected": db_healthy,
            "type": "sqlite" if "sqlite" in settings.database_url else "unknown",
            "error": db_error
        },
        "features": {
            "document_processing": False,  # Stage 2
            "embeddings": False,            # Stage 3
            "search": False,                # Stage 4
            "rag": False,                   # Stage 5
            "summaries": False,             # Stage 7
            "quizzes": False                # Stage 7
        }
    }


@router.get("/health/simple")
async def simple_health_check():
    """
    Simple health check that just confirms the API is responding.
    
    Useful for quick checks without database queries.
    """
    return {"status": "ok"}
