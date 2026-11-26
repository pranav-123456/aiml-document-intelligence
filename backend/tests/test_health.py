"""
Tests for health check endpoints.

These tests verify that the health endpoints work correctly and return
the expected information.
"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root_endpoint():
    """Test the root endpoint returns API information."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data
    assert "status" in data
    assert data["status"] == "running"


def test_simple_health_check():
    """Test the simple health check endpoint."""
    response = client.get("/api/health/simple")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_comprehensive_health_check():
    """Test the comprehensive health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    
    # Check status
    assert "status" in data
    assert data["status"] in ["healthy", "unhealthy"]
    
    # Check application info
    assert "application" in data
    assert "name" in data["application"]
    assert "version" in data["application"]
    assert "environment" in data["application"]
    
    # Check Python version info
    assert "python" in data
    assert "version" in data["python"]
    assert "supported" in data["python"]
    assert data["python"]["supported"] is True  # Should be true if running on 3.11 or 3.12
    
    # Check database info
    assert "database" in data
    assert "connected" in data["database"]
    assert "type" in data["database"]
    
    # Check features (all should be False in Stage 1)
    assert "features" in data
    assert data["features"]["document_processing"] is False
    assert data["features"]["embeddings"] is False
    assert data["features"]["search"] is False
    assert data["features"]["rag"] is False
    assert data["features"]["summaries"] is False
    assert data["features"]["quizzes"] is False


def test_health_check_database_connection():
    """Test that health check includes database connectivity status."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    
    # Database should be connected
    assert data["database"]["connected"] is True
    
    # If database is connected, overall status should be healthy
    if data["database"]["connected"]:
        assert data["status"] == "healthy"
