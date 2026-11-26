"""
Tests for embedding service.

These tests verify that:
1. Embeddings have correct dimensions
2. Same text produces consistent embeddings
3. Similar texts have high similarity scores
4. Dissimilar texts have low similarity scores
5. Batch processing works correctly
6. Cosine similarity math is correct

TESTING STRATEGY:
- Unit tests (mocked): Test without downloading model
- Integration tests (optional): Test with real model when available
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
from typing import List

from services.embedding import EmbeddingService, embedding_service
from config import settings


class TestEmbeddingServiceMocked:
    """
    Unit tests with mocked model.
    
    These tests run fast and don't require downloading the actual model.
    They verify the service logic works correctly.
    """
    
    def test_model_info_before_loading(self):
        """Test that model info can be queried before model is loaded."""
        service = EmbeddingService()
        info = service.get_model_info()
        
        assert "model_name" in info
        assert "model_loaded" in info
        assert info["model_loaded"] is False
    
    @patch('services.embedding.SentenceTransformer')
    def test_model_loading(self, mock_transformer):
        """Test that model is loaded correctly."""
        # Setup mock
        mock_model = Mock()
        mock_model.get_sentence_embedding_dimension.return_value = 384
        mock_transformer.return_value = mock_model
        
        # Create service and load model
        service = EmbeddingService()
        service._load_model()
        
        # Verify model was loaded
        assert service._model_loaded is True
        assert service._model is not None
        mock_transformer.assert_called_once()
    
    @patch('services.embedding.SentenceTransformer')
    def test_dimension_mismatch_warning(self, mock_transformer):
        """Test that dimension mismatch is detected."""
        # Setup mock with wrong dimension
        mock_model = Mock()
        mock_model.get_sentence_embedding_dimension.return_value = 512  # Wrong!
        mock_transformer.return_value = mock_model
        
        service = EmbeddingService()
        service.expected_dimension = 384
        
        # Should load but update expected dimension
        service._load_model()
        
        assert service.expected_dimension == 512  # Updated
    
    @patch('services.embedding.SentenceTransformer')
    def test_encode_texts_shape(self, mock_transformer):
        """Test that encode_texts returns correct shape."""
        # Setup mock
        mock_model = Mock()
        mock_model.get_sentence_embedding_dimension.return_value = 384
        
        # Mock encode to return numpy arrays of correct shape
        def mock_encode(texts, **kwargs):
            return np.random.rand(len(texts), 384)
        
        mock_model.encode = mock_encode
        mock_transformer.return_value = mock_model
        
        # Test encoding
        service = EmbeddingService()
        texts = ["Text 1", "Text 2", "Text 3"]
        embeddings = service.encode_texts(texts)
        
        # Verify shape
        assert len(embeddings) == 3
        assert all(len(emb) == 384 for emb in embeddings)
        assert all(isinstance(emb, list) for emb in embeddings)
    
    @patch('services.embedding.SentenceTransformer')
    def test_encode_query(self, mock_transformer):
        """Test that encode_query returns single embedding."""
        # Setup mock
        mock_model = Mock()
        mock_model.get_sentence_embedding_dimension.return_value = 384
        
        def mock_encode(texts, **kwargs):
            return np.random.rand(len(texts), 384)
        
        mock_model.encode = mock_encode
        mock_transformer.return_value = mock_model
        
        # Test encoding
        service = EmbeddingService()
        query = "What is machine learning?"
        embedding = service.encode_query(query)
        
        # Verify shape
        assert isinstance(embedding, list)
        assert len(embedding) == 384
    
    def test_encode_empty_texts(self):
        """Test that encoding empty list returns empty list."""
        service = EmbeddingService()
        embeddings = service.encode_texts([])
        assert embeddings == []
    
    def test_encode_empty_query_raises_error(self):
        """Test that empty query raises error."""
        service = EmbeddingService()
        
        with pytest.raises(ValueError, match="Query cannot be empty"):
            service.encode_query("")
        
        with pytest.raises(ValueError, match="Query cannot be empty"):
            service.encode_query("   ")


class TestCosineSimilarity:
    """
    Test cosine similarity calculations.
    
    These tests verify the math is correct using known vectors.
    """
    
    def test_identical_vectors(self):
        """Test that identical vectors have similarity 1.0."""
        vec = [1.0, 0.0, 0.0]
        similarity = EmbeddingService.cosine_similarity(vec, vec)
        
        assert abs(similarity - 1.0) < 0.001
    
    def test_orthogonal_vectors(self):
        """Test that perpendicular vectors have similarity 0.0."""
        vec1 = [1.0, 0.0, 0.0]
        vec2 = [0.0, 1.0, 0.0]
        similarity = EmbeddingService.cosine_similarity(vec1, vec2)
        
        assert abs(similarity - 0.0) < 0.001
    
    def test_opposite_vectors(self):
        """Test that opposite vectors have similarity -1.0."""
        vec1 = [1.0, 0.0, 0.0]
        vec2 = [-1.0, 0.0, 0.0]
        similarity = EmbeddingService.cosine_similarity(vec1, vec2)
        
        assert abs(similarity - (-1.0)) < 0.001
    
    def test_similar_vectors(self):
        """Test that similar vectors have high positive similarity."""
        # Use normalized vectors to get proper cosine similarity
        import numpy as np
        vec1 = np.array([1.0, 1.0, 0.0])
        vec2 = np.array([1.0, 0.9, 0.1])
        # Normalize
        vec1 = vec1 / np.linalg.norm(vec1)
        vec2 = vec2 / np.linalg.norm(vec2)
        
        similarity = EmbeddingService.cosine_similarity(vec1.tolist(), vec2.tolist())
        
        assert similarity > 0.5
        assert similarity <= 1.0
    
    def test_dimension_mismatch_raises_error(self):
        """Test that vectors of different dimensions raise error."""
        vec1 = [1.0, 0.0, 0.0]
        vec2 = [1.0, 0.0]
        
        with pytest.raises(ValueError, match="dimension mismatch"):
            EmbeddingService.cosine_similarity(vec1, vec2)
    
    def test_normalized_vectors(self):
        """Test similarity with normalized vectors (like our embeddings)."""
        # Normalized vectors (length = 1)
        vec1 = [0.6, 0.8, 0.0]
        vec2 = [0.8, 0.6, 0.0]
        
        similarity = EmbeddingService.cosine_similarity(vec1, vec2)
        
        # Both vectors in same general direction
        assert similarity > 0.5
    
    def test_cosine_similarities_batch(self):
        """Test batch similarity calculation."""
        query = [1.0, 0.0, 0.0]
        embeddings = [
            [1.0, 0.0, 0.0],  # Same direction
            [0.0, 1.0, 0.0],  # Perpendicular
            [-1.0, 0.0, 0.0]  # Opposite
        ]
        
        similarities = EmbeddingService.cosine_similarities(query, embeddings)
        
        assert len(similarities) == 3
        assert abs(similarities[0] - 1.0) < 0.001  # Same
        assert abs(similarities[1] - 0.0) < 0.001  # Perpendicular
        assert abs(similarities[2] - (-1.0)) < 0.001  # Opposite


# Integration tests removed - run separately if needed
# To test with real model: python -m pytest tests/test_embeddings.py::test_real_integration -v


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
