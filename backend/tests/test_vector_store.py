"""
Tests for vector store service (ChromaDB integration).

These tests verify that:
1. Chunks can be added to the vector store
2. Semantic search returns relevant results
3. Document filtering works correctly
4. Deletion removes vectors properly
5. Empty collections are handled gracefully
"""

import pytest
import tempfile
import shutil
from typing import List

from services.vector_store import VectorStore, ChunkData, SearchResult


# Test configuration
TEST_EMBEDDING_DIM = 384


def create_mock_embedding(seed: int = 0) -> List[float]:
    """
    Create a mock embedding vector for testing.
    
    Uses a deterministic pattern so we can predict similarity.
    """
    import math
    # Create a normalized vector based on seed
    base = [math.sin(i + seed) for i in range(TEST_EMBEDDING_DIM)]
    # Normalize to unit length
    magnitude = math.sqrt(sum(x**2 for x in base))
    return [x / magnitude for x in base]


@pytest.fixture
def temp_vector_store():
    """Create a temporary vector store for testing."""
    temp_dir = tempfile.mkdtemp()
    store = VectorStore(
        persist_directory=temp_dir,
        collection_name="test_collection"
    )
    
    yield store
    
    # Cleanup
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def sample_chunks():
    """Create sample chunk data for testing."""
    chunks = [
        ChunkData(
            chunk_id=1,
            document_id=1,
            content="Machine learning is a subset of artificial intelligence.",
            embedding=create_mock_embedding(1),
            filename="ai_intro.txt",
            chunk_index=0,
            source_page="1",
            source_section="Introduction",
            embedding_model="test-model"
        ),
        ChunkData(
            chunk_id=2,
            document_id=1,
            content="Neural networks are inspired by biological neural networks.",
            embedding=create_mock_embedding(2),
            filename="ai_intro.txt",
            chunk_index=1,
            source_page="2",
            source_section="Neural Networks",
            embedding_model="test-model"
        ),
        ChunkData(
            chunk_id=3,
            document_id=2,
            content="Python is a popular programming language for data science.",
            embedding=create_mock_embedding(10),  # Different seed = different embedding
            filename="python_guide.txt",
            chunk_index=0,
            source_page="1",
            embedding_model="test-model"
        ),
    ]
    return chunks


def test_add_chunks(temp_vector_store, sample_chunks):
    """Test adding chunks to the vector store."""
    count = temp_vector_store.add_chunks(sample_chunks)
    
    assert count == 3
    
    # Verify collection info
    info = temp_vector_store.get_collection_info()
    assert info['total_chunks'] == 3
    assert info['collection_name'] == 'test_collection'


def test_add_empty_chunks(temp_vector_store):
    """Test adding empty list of chunks."""
    count = temp_vector_store.add_chunks([])
    assert count == 0


def test_search_basic(temp_vector_store, sample_chunks):
    """Test basic semantic search."""
    # Add chunks
    temp_vector_store.add_chunks(sample_chunks)
    
    # Search with an embedding similar to chunk 1
    query_embedding = create_mock_embedding(1)
    results = temp_vector_store.search(query_embedding, top_k=3)
    
    assert len(results) > 0
    assert all(isinstance(r, SearchResult) for r in results)
    
    # Results should be ordered by score (descending)
    scores = [r.score for r in results]
    assert scores == sorted(scores, reverse=True)
    
    # First result should be chunk 1 (exact match)
    assert results[0].chunk_id == 1
    assert results[0].score > 0.99  # Very high similarity


def test_search_with_document_filter(temp_vector_store, sample_chunks):
    """Test search with document ID filtering."""
    temp_vector_store.add_chunks(sample_chunks)
    
    # Search only in document 1
    query_embedding = create_mock_embedding(1)
    results = temp_vector_store.search(
        query_embedding,
        top_k=10,
        filter_document_id=1
    )
    
    # Should only return chunks from document 1
    assert len(results) == 2
    assert all(r.document_id == 1 for r in results)


def test_search_top_k(temp_vector_store, sample_chunks):
    """Test that top_k parameter works correctly."""
    temp_vector_store.add_chunks(sample_chunks)
    
    query_embedding = create_mock_embedding(1)
    
    # Request only 1 result
    results = temp_vector_store.search(query_embedding, top_k=1)
    assert len(results) == 1
    
    # Request 2 results
    results = temp_vector_store.search(query_embedding, top_k=2)
    assert len(results) == 2


def test_search_empty_collection(temp_vector_store):
    """Test search on empty collection."""
    query_embedding = create_mock_embedding(1)
    results = temp_vector_store.search(query_embedding, top_k=10)
    
    assert results == []


def test_delete_by_document_id(temp_vector_store, sample_chunks):
    """Test deleting all chunks for a document."""
    temp_vector_store.add_chunks(sample_chunks)
    
    # Verify initial count
    info = temp_vector_store.get_collection_info()
    assert info['total_chunks'] == 3
    
    # Delete document 1 chunks
    deleted = temp_vector_store.delete_by_document_id(1)
    assert deleted == 2
    
    # Verify remaining count
    info = temp_vector_store.get_collection_info()
    assert info['total_chunks'] == 1
    
    # Search should only return document 2 chunks
    query_embedding = create_mock_embedding(1)
    results = temp_vector_store.search(query_embedding, top_k=10)
    assert len(results) == 1
    assert results[0].document_id == 2


def test_delete_by_chunk_ids(temp_vector_store, sample_chunks):
    """Test deleting specific chunks by IDs."""
    temp_vector_store.add_chunks(sample_chunks)
    
    # Delete chunks 1 and 2
    deleted = temp_vector_store.delete_by_chunk_ids([1, 2])
    assert deleted == 2
    
    # Verify remaining count
    info = temp_vector_store.get_collection_info()
    assert info['total_chunks'] == 1


def test_delete_nonexistent_document(temp_vector_store):
    """Test deleting chunks for non-existent document."""
    deleted = temp_vector_store.delete_by_document_id(999)
    assert deleted == 0


def test_upsert_behavior(temp_vector_store, sample_chunks):
    """Test that adding same chunk_id updates the existing one."""
    # Add chunks
    temp_vector_store.add_chunks(sample_chunks)
    
    # Modify chunk 1 and add again
    modified_chunk = ChunkData(
        chunk_id=1,
        document_id=1,
        content="UPDATED CONTENT",
        embedding=create_mock_embedding(1),
        filename="ai_intro.txt",
        chunk_index=0,
        embedding_model="test-model"
    )
    
    temp_vector_store.add_chunks([modified_chunk])
    
    # Total should still be 3 (upsert, not insert)
    info = temp_vector_store.get_collection_info()
    assert info['total_chunks'] == 3
    
    # Search for chunk 1 should return updated content
    query_embedding = create_mock_embedding(1)
    results = temp_vector_store.search(query_embedding, top_k=1)
    assert results[0].content == "UPDATED CONTENT"


def test_health_check(temp_vector_store):
    """Test health check functionality."""
    health = temp_vector_store.health_check()
    
    assert health['status'] == 'healthy'
    assert 'total_chunks' in health
    assert health['collection_name'] == 'test_collection'


def test_collection_info(temp_vector_store, sample_chunks):
    """Test collection info retrieval."""
    temp_vector_store.add_chunks(sample_chunks)
    
    info = temp_vector_store.get_collection_info()
    
    assert info['collection_name'] == 'test_collection'
    assert info['total_chunks'] == 3
    assert info['embedding_dimension'] == TEST_EMBEDDING_DIM
    assert 'sample_chunk' in info
    assert info['sample_chunk'] is not None


def test_search_result_metadata(temp_vector_store, sample_chunks):
    """Test that search results include all metadata."""
    temp_vector_store.add_chunks(sample_chunks)
    
    query_embedding = create_mock_embedding(1)
    results = temp_vector_store.search(query_embedding, top_k=1)
    
    result = results[0]
    assert result.chunk_id == 1
    assert result.document_id == 1
    assert result.content == "Machine learning is a subset of artificial intelligence."
    assert result.filename == "ai_intro.txt"
    assert result.chunk_index == 0
    assert result.source_page == "1"
    assert result.source_section == "Introduction"
    assert 0.0 <= result.score <= 1.0
    assert result.distance >= 0.0


def test_invalid_embedding_dimension(temp_vector_store):
    """Test that invalid embedding dimensions are rejected."""
    invalid_chunk = ChunkData(
        chunk_id=999,
        document_id=1,
        content="Test content",
        embedding=[0.1, 0.2, 0.3],  # Wrong dimension (3 instead of 384)
        filename="test.txt",
        chunk_index=0,
        embedding_model="test-model"
    )
    
    # Should skip invalid chunk
    count = temp_vector_store.add_chunks([invalid_chunk])
    assert count == 0


def test_search_with_invalid_query_dimension(temp_vector_store, sample_chunks):
    """Test that search rejects query with wrong dimension."""
    temp_vector_store.add_chunks(sample_chunks)
    
    invalid_query = [0.1, 0.2, 0.3]  # Wrong dimension
    
    with pytest.raises(ValueError, match="dimension mismatch"):
        temp_vector_store.search(invalid_query, top_k=5)


def test_persistence(sample_chunks):
    """Test that data persists between client instances."""
    temp_dir = tempfile.mkdtemp()
    
    try:
        # Create store and add data
        store1 = VectorStore(persist_directory=temp_dir, collection_name="persist_test")
        store1.add_chunks(sample_chunks)
        
        # Create new store instance with same directory
        store2 = VectorStore(persist_directory=temp_dir, collection_name="persist_test")
        
        # Data should still be there
        info = store2.get_collection_info()
        assert info['total_chunks'] == 3
        
        # Search should work
        query_embedding = create_mock_embedding(1)
        results = store2.search(query_embedding, top_k=3)
        assert len(results) == 3
        
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    # Run tests with verbose output
    pytest.main([__file__, "-v", "--tb=short"])
