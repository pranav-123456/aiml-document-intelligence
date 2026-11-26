"""
Tests for document upload, processing, and management.

These tests verify:
1. File upload and validation
2. Text extraction from various formats
3. Document listing and retrieval
4. Chunk inspection
5. Document deletion
"""

import pytest
import os
from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import io

from main import app
from database import Base, get_db
from models.document import Document, DocumentStatus
from models.chunk import Chunk

# Test database setup
TEST_DATABASE_URL = "sqlite:///./test_researchmate.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    """Create test database before each test, drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    # Close all connections
    engine.dispose()
    # Clean up test database file
    import time
    time.sleep(0.1)  # Brief pause for Windows file handles
    try:
        if os.path.exists("test_researchmate.db"):
            os.remove("test_researchmate.db")
    except PermissionError:
        pass  # File still in use, will be cleaned up eventually


@pytest.fixture
def sample_txt_file():
    """Create a sample text file for testing."""
    content = """PAGE 1

SECTION 1: Introduction

This is a test document for the ResearchMate AI system.
It contains some text that will be processed and chunked.

PAGE 2

SECTION 2: Methods

Here we describe the methods used in our fictional research.
This section contains different information from section 1.
"""
    return ("test_document.txt", content.encode(), "text/plain")


@pytest.fixture
def sample_md_file():
    """Create a sample markdown file for testing."""
    content = """# Test Document

## Introduction

This is a markdown test document.

## Methods

This section describes methods.
"""
    return ("test_document.md", content.encode(), "text/markdown")


def test_upload_txt_document(sample_txt_file):
    """Test uploading a valid text document."""
    filename, content, content_type = sample_txt_file
    
    files = {"file": (filename, io.BytesIO(content), content_type)}
    response = client.post("/api/documents/upload", files=files)
    
    if response.status_code != 200:
        print(f"Error: {response.json()}")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "document" in data
    assert data["document"]["status"] == "ready"
    assert data["document"]["original_name"] == filename
    assert data["document"]["file_type"] == "txt"
    assert data["chunk_count"] > 0


def test_upload_md_document(sample_md_file):
    """Test uploading a valid markdown document."""
    filename, content, content_type = sample_md_file
    
    files = {"file": (filename, io.BytesIO(content), content_type)}
    response = client.post("/api/documents/upload", files=files)
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["document"]["status"] == "ready"
    assert data["document"]["file_type"] == "md"


def test_upload_real_sample_document():
    """Test uploading one of the actual sample documents from sample_files/research/."""
    # Path to actual sample document
    sample_path = Path("../sample_files/research/neural_networks_overfitting.txt")
    
    if not sample_path.exists():
        pytest.skip("Sample document not found")
    
    with open(sample_path, 'rb') as f:
        files = {"file": ("neural_networks_overfitting.txt", f, "text/plain")}
        response = client.post("/api/documents/upload", files=files)
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["document"]["status"] == "ready"
    assert data["chunk_count"] > 10  # Sample doc should produce many chunks
    
    # Verify chunks have page/section metadata
    doc_id = data["document"]["id"]
    chunks_response = client.get(f"/api/documents/{doc_id}/chunks?limit=5")
    assert chunks_response.status_code == 200
    
    chunks_data = chunks_response.json()
    chunks = chunks_data["chunks"]
    
    # Check that some chunks have source metadata
    has_page = any(c["source_page"] for c in chunks)
    has_section = any(c["source_section"] for c in chunks)
    
    assert has_page or has_section, "Chunks should have source metadata"


def test_upload_empty_file():
    """Test that empty files are rejected."""
    files = {"file": ("empty.txt", io.BytesIO(b""), "text/plain")}
    response = client.post("/api/documents/upload", files=files)
    
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_upload_unsupported_extension():
    """Test that unsupported file types are rejected."""
    content = b"This is an executable file"
    files = {"file": ("malicious.exe", io.BytesIO(content), "application/octet-stream")}
    response = client.post("/api/documents/upload", files=files)
    
    assert response.status_code == 400
    assert "not allowed" in response.json()["detail"].lower()


def test_upload_too_large_file():
    """Test that files exceeding size limit are rejected."""
    # Create a file larger than the limit (50MB default)
    large_content = b"x" * (51 * 1024 * 1024)  # 51 MB
    files = {"file": ("large.txt", io.BytesIO(large_content), "text/plain")}
    response = client.post("/api/documents/upload", files=files)
    
    assert response.status_code == 400
    assert "size" in response.json()["detail"].lower()


def test_list_documents(sample_txt_file):
    """Test listing uploaded documents."""
    # Upload a document first
    filename, content, content_type = sample_txt_file
    files = {"file": (filename, io.BytesIO(content), content_type)}
    client.post("/api/documents/upload", files=files)
    
    # List documents
    response = client.get("/api/documents")
    assert response.status_code == 200
    
    data = response.json()
    assert "documents" in data
    assert data["total"] > 0
    assert len(data["documents"]) > 0


def test_list_documents_with_status_filter(sample_txt_file):
    """Test filtering documents by status."""
    # Upload a document
    filename, content, content_type = sample_txt_file
    files = {"file": (filename, io.BytesIO(content), content_type)}
    client.post("/api/documents/upload", files=files)
    
    # Filter by status
    response = client.get("/api/documents?status=ready")
    assert response.status_code == 200
    
    data = response.json()
    for doc in data["documents"]:
        assert doc["status"] == "ready"


def test_get_document_details(sample_txt_file):
    """Test retrieving detailed document information."""
    # Upload a document
    filename, content, content_type = sample_txt_file
    files = {"file": (filename, io.BytesIO(content), content_type)}
    upload_response = client.post("/api/documents/upload", files=files)
    doc_id = upload_response.json()["document"]["id"]
    
    # Get details
    response = client.get(f"/api/documents/{doc_id}")
    assert response.status_code == 200
    
    data = response.json()
    assert "document" in data
    assert "extraction_metadata" in data
    assert "chunk_stats" in data
    assert "sample_chunks" in data
    
    # Verify chunk stats
    assert data["chunk_stats"]["total_chunks"] > 0
    assert data["chunk_stats"]["avg_chunk_size"] > 0


def test_get_document_chunks(sample_txt_file):
    """Test retrieving all chunks for a document."""
    # Upload a document
    filename, content, content_type = sample_txt_file
    files = {"file": (filename, io.BytesIO(content), content_type)}
    upload_response = client.post("/api/documents/upload", files=files)
    doc_id = upload_response.json()["document"]["id"]
    
    # Get chunks
    response = client.get(f"/api/documents/{doc_id}/chunks")
    assert response.status_code == 200
    
    data = response.json()
    assert "chunks" in data
    assert data["total_chunks"] > 0
    assert len(data["chunks"]) > 0
    
    # Verify chunk structure
    chunk = data["chunks"][0]
    assert "content" in chunk
    assert "chunk_index" in chunk
    assert "char_count" in chunk


def test_get_chunks_with_pagination(sample_txt_file):
    """Test chunk pagination."""
    # Upload a document
    filename, content, content_type = sample_txt_file
    files = {"file": (filename, io.BytesIO(content), content_type)}
    upload_response = client.post("/api/documents/upload", files=files)
    doc_id = upload_response.json()["document"]["id"]
    
    # Get first page
    response1 = client.get(f"/api/documents/{doc_id}/chunks?skip=0&limit=2")
    assert response1.status_code == 200
    data1 = response1.json()
    
    # Get second page
    response2 = client.get(f"/api/documents/{doc_id}/chunks?skip=2&limit=2")
    assert response2.status_code == 200
    data2 = response2.json()
    
    # Verify pagination works
    if data1["total_chunks"] > 2:
        assert data1["chunks"][0]["id"] != data2["chunks"][0]["id"]


def test_delete_document(sample_txt_file):
    """Test deleting a document."""
    # Upload a document
    filename, content, content_type = sample_txt_file
    files = {"file": (filename, io.BytesIO(content), content_type)}
    upload_response = client.post("/api/documents/upload", files=files)
    doc_id = upload_response.json()["document"]["id"]
    
    # Delete it
    response = client.delete(f"/api/documents/{doc_id}")
    assert response.status_code == 200
    assert "deleted successfully" in response.json()["message"]
    
    # Verify it's gone
    get_response = client.get(f"/api/documents/{doc_id}")
    assert get_response.status_code == 404


def test_delete_document_cascades_to_chunks(sample_txt_file):
    """Test that deleting a document also deletes its chunks."""
    # Upload a document
    filename, content, content_type = sample_txt_file
    files = {"file": (filename, io.BytesIO(content), content_type)}
    upload_response = client.post("/api/documents/upload", files=files)
    doc_id = upload_response.json()["document"]["id"]
    
    # Verify chunks exist
    chunks_response = client.get(f"/api/documents/{doc_id}/chunks")
    assert chunks_response.json()["total_chunks"] > 0
    
    # Delete document
    client.delete(f"/api/documents/{doc_id}")
    
    # Verify chunks are gone too
    chunks_response = client.get(f"/api/documents/{doc_id}/chunks")
    assert chunks_response.status_code == 404


def test_get_nonexistent_document():
    """Test retrieving a document that doesn't exist."""
    response = client.get("/api/documents/99999")
    assert response.status_code == 404


def test_delete_nonexistent_document():
    """Test deleting a document that doesn't exist."""
    response = client.delete("/api/documents/99999")
    assert response.status_code == 404

