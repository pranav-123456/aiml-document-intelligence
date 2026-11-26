"""
Tests for semantic search API endpoints.

These tests verify that the search API works correctly end-to-end.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import tempfile
import shutil

from main import app
from database import Base, get_db
from models.document import Document, DocumentStatus
from models.chunk import Chunk
from services.vector_store import vector_store, ChunkData
import math


# Test database setup
TEST_DATABASE_URL = "sqlite:///./test_search.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_mock_embedding(seed: int = 0, dim: int = 384) -> list:
    """Create a mock embedding for testing."""
    base = [math.sin(i + seed) for i in range(dim)]
    magnitude = math.sqrt(sum(x**2 for x in base))
    return [x / magnitude for x in base]


@pytest.fixture(scope="function")
def test_db():
    """Create a fresh test database for each test."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def test_vector_store():
    """Create a temporary vector store for testing."""
    temp_dir = tempfile.mkdtemp()
    
    # Reset vector store to use temp directory
    original_dir = vector_store.persist_directory
    vector_store.persist_directory = temp_dir
    vector_store._initialize_client()
    
    yield vector_store
    
    # Cleanup
    vector_store.persist_directory = original_dir
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def client(test_db, test_vector_store):
    """Create test client with test database."""
    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def setup_test_data(test_db, test_vector_store):
    """Setup test documents and chunks with embeddings."""
    db = TestingSessionLocal()
    
    try:
        # Create test document
        doc = Document(
            id=1,
            filename="test_doc.txt",
            original_name="Test Document.txt",
            file_type="txt",
            file_size=1000,
            status=DocumentStatus.READY,
            text_content="This is a test document about machine learning."
        )
        db.add(doc)
        db.commit()
        
        # Create test chunks with embeddings
        chunks = []
        chunk_data_list = []
        
        for i in range(3):
            embedding = create_mock_embedding(i)
            
            chunk = Chunk(
                id=i + 1,
                document_id=1,
                content=f"Chunk {i+1}: Machine learning content",
                chunk_index=i,
                char_count=100,
                embedding=embedding,
                embedding_model="test-model"
            )
            db.add(chunk)
            chunks.append(chunk)
        
        db.commit()
        
        # Refresh to get IDs
        for chunk in chunks:
            db.refresh(chunk)
            chunk_data_list.append(ChunkData(
                chunk_id=chunk.id,
                document_id=chunk.document_id,
                content=chunk.content,
                embedding=chunk.embedding,
                filename=doc.original_name,
                chunk_index=chunk.chunk_index,
                embedding_model=chunk.embedding_model
            ))
        
        # Add to vector store
        test_vector_store.add_chunks(chunk_data_list)
        
        return {"document_id": doc.id, "chunk_count": len(chunks)}
        
    finally:
        db.close()


def test_semantic_search_endpoint(client, setup_test_data):
    """Test POST /api/search/semantic endpoint."""
    response = client.post(
        "/api/search/semantic",
        json={
            "query": "machine learning",
            "top_k": 5
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "results" in data
    assert "query" in data
    assert "total_results" in data
    assert "search_time_ms" in data
    assert "embedding_model" in data
    
    assert data["query"] == "machine learning"
    assert len(data["results"]) > 0
    assert len(data["results"]) <= 5


def test_semantic_search_with_document_filter(client, setup_test_data):
    """Test search with document_id filter."""
    response = client.post(
        "/api/search/semantic",
        json={
            "query": "machine learning",
            "top_k": 5,
            "document_id": 1
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    # All results should be from document 1
    assert all(r["document_id"] == 1 for r in data["results"])


def test_semantic_search_result_structure(client, setup_test_data):
    """Test that search results have correct structure."""
    response = client.post(
        "/api/search/semantic",
        json={
            "query": "test query",
            "top_k": 1
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    if data["results"]:
        result = data["results"][0]
        
        # Check required fields
        assert "chunk_id" in result
        assert "document_id" in result
        assert "document_name" in result
        assert "content" in result
        assert "score" in result
        assert "distance" in result
        assert "chunk_index" in result
        
        # Check types
        assert isinstance(result["chunk_id"], int)
        assert isinstance(result["document_id"], int)
        assert isinstance(result["document_name"], str)
        assert isinstance(result["content"], str)
        assert isinstance(result["score"], (int, float))
        assert isinstance(result["distance"], (int, float))
        
        # Score should be between 0 and 1
        assert 0.0 <= result["score"] <= 1.0


def test_semantic_search_empty_query(client):
    """Test that empty query is rejected."""
    response = client.post(
        "/api/search/semantic",
        json={
            "query": "",
            "top_k": 5
        }
    )
    
    assert response.status_code == 422  # Validation error


def test_semantic_search_invalid_top_k(client):
    """Test that invalid top_k values are rejected."""
    # top_k too large
    response = client.post(
        "/api/search/semantic",
        json={
            "query": "test",
            "top_k": 1000
        }
    )
    
    assert response.status_code == 422


def test_search_stats_endpoint(client, setup_test_data):
    """Test GET /api/search/stats endpoint."""
    response = client.get("/api/search/stats")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "collection_info" in data
    assert "health" in data
    assert "config" in data
    
    # Check collection info
    assert data["collection_info"]["total_chunks"] == 3
    
    # Check health
    assert data["health"]["status"] == "healthy"
    
    # Check config
    assert "embedding_model" in data["config"]
    assert "embedding_dimension" in data["config"]


def test_search_experiment_endpoint(client, setup_test_data):
    """Test POST /api/search/experiment endpoint."""
    response = client.post(
        "/api/search/experiment?query1=machine learning&query2=neural networks&top_k=2"
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "query1" in data
    assert "query2" in data
    assert "query_similarity" in data
    assert "results1" in data
    assert "results2" in data
    assert "overlapping_chunks" in data
    
    assert data["query1"] == "machine learning"
    assert data["query2"] == "neural networks"
    assert isinstance(data["query_similarity"], (int, float))
    assert 0.0 <= data["query_similarity"] <= 1.0


def test_search_on_empty_collection(client):
    """Test search when no documents are indexed."""
    response = client.post(
        "/api/search/semantic",
        json={
            "query": "test query",
            "top_k": 5
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["results"] == []
    assert data["total_results"] == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
