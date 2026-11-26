"""
Text embedding service using Sentence Transformers.

WHAT ARE EMBEDDINGS?
Embeddings are dense vector representations of text. Each piece of text (sentence,
paragraph, document) is converted into a fixed-length array of numbers (a vector).

WHY EMBEDDINGS?
- Similar texts produce similar vectors (measured by cosine similarity)
- Enables semantic search: find documents by meaning, not just keywords
- Foundation for RAG: retrieve relevant context based on question meaning

EXAMPLE:
- "The cat sat on the mat" → [0.23, -0.45, 0.67, ..., 0.12]  (384 numbers)
- "A feline rested on a rug" → [0.25, -0.43, 0.65, ..., 0.15]  (similar vector!)
- "Python programming tutorial" → [-0.67, 0.89, -0.23, ..., 0.78]  (different vector)

KEY CONCEPTS:
1. Vector Dimension: Length of the array (384 for our model)
   - Higher dimensions can capture more nuance but are slower
   - 384 is a good balance for semantic search

2. Cosine Similarity: Measure of vector similarity (-1 to 1)
   - 1.0 = identical meaning
   - 0.5-0.9 = semantically similar
   - 0.0 = unrelated
   - Negative = opposite meaning

3. Model Consistency: CRITICAL - Use same model for documents AND queries
   - Vectors from different models are incompatible
   - Like comparing meters to feet without conversion

4. Embeddings ≠ Answers
   - Embeddings help FIND relevant text
   - LLMs use retrieved text to GENERATE answers
   - This is the "Retrieval" in RAG (Retrieval-Augmented Generation)
"""

import numpy as np
from typing import List, Optional, Tuple
import logging
from sentence_transformers import SentenceTransformer

from config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """
    Service for generating text embeddings using Sentence Transformers.
    
    This service loads a pretrained model once and reuses it for all requests.
    Models are cached locally after first download (~90MB for all-MiniLM-L6-v2).
    
    LEARNING NOTE: This demonstrates local ML inference - no API calls needed!
    You can inspect the model, understand its behavior, and run it offline.
    """
    
    def __init__(
        self,
        model_name: Optional[str] = None,
        device: Optional[str] = None
    ):
        """
        Initialize embedding service.
        
        Args:
            model_name: Sentence Transformers model identifier
            device: "cpu" or "cuda" for GPU acceleration
        """
        self.model_name = model_name or settings.embedding_model
        self.device = device or settings.embedding_device
        self.expected_dimension = settings.embedding_dimension
        
        self._model: Optional[SentenceTransformer] = None
        self._model_loaded = False
        self._load_error: Optional[str] = None
    
    def _load_model(self) -> None:
        """
        Load the Sentence Transformers model.
        
        This is called lazily on first use. The model is cached in memory
        and reused for all subsequent requests.
        
        FIRST RUN: Will download model from HuggingFace (~90MB)
        SUBSEQUENT RUNS: Loads from local cache (fast)
        
        Error Handling:
        - Network issues: Clear error message
        - Invalid model name: Suggest checking HuggingFace
        - Incompatible dimensions: Warn about configuration mismatch
        """
        if self._model_loaded:
            return
        
        try:
            logger.info(f"Loading embedding model: {self.model_name}")
            logger.info(f"Device: {self.device}")
            logger.info("First run will download model (~90MB)...")
            
            # Load model
            self._model = SentenceTransformer(self.model_name, device=self.device)
            
            # Verify dimension matches configuration
            actual_dimension = self._model.get_sentence_embedding_dimension()
            
            if actual_dimension != self.expected_dimension:
                logger.warning(
                    f"Model dimension mismatch! "
                    f"Expected {self.expected_dimension}, got {actual_dimension}. "
                    f"Update settings.embedding_dimension to {actual_dimension}"
                )
                self.expected_dimension = actual_dimension
            
            self._model_loaded = True
            logger.info(f"Model loaded successfully. Dimension: {actual_dimension}")
            
        except Exception as e:
            self._load_error = str(e)
            logger.error(f"Failed to load embedding model: {e}")
            
            # Provide helpful error messages
            if "No such file or directory" in str(e) or "Connection" in str(e):
                logger.error(
                    "Model download failed. Check internet connection or "
                    "verify model name at https://huggingface.co/sentence-transformers"
                )
            raise RuntimeError(
                f"Failed to load embedding model '{self.model_name}': {e}"
            ) from e
    
    def encode_texts(
        self,
        texts: List[str],
        batch_size: Optional[int] = None,
        show_progress: bool = False
    ) -> List[List[float]]:
        """
        Generate embeddings for a list of texts.
        
        This is the main method for encoding document chunks.
        Processes texts in batches for efficiency.
        
        Args:
            texts: List of text strings to encode
            batch_size: Batch size for processing (default from config)
            show_progress: Whether to show progress bar
            
        Returns:
            List of embedding vectors, each is a list of floats
            
        Example:
            texts = ["Machine learning intro", "Neural networks explained"]
            embeddings = service.encode_texts(texts)
            # Returns: [[0.23, -0.45, ...], [0.67, 0.12, ...]]
            
        LEARNING NOTE: Batch processing is much faster than encoding one at a time!
        The model can process multiple texts in parallel.
        """
        if not texts:
            return []
        
        # Load model if not already loaded
        self._load_model()
        
        if not self._model:
            raise RuntimeError("Embedding model not loaded")
        
        # Use configured batch size if not specified
        batch_size = batch_size or settings.embedding_batch_size
        
        try:
            # Encode texts
            # normalize_embeddings=True ensures vectors are unit length (for cosine similarity)
            embeddings = self._model.encode(
                texts,
                batch_size=batch_size,
                show_progress_bar=show_progress,
                normalize_embeddings=True,
                convert_to_numpy=True
            )
            
            # Convert numpy arrays to Python lists for JSON serialization
            embeddings_list = [emb.tolist() for emb in embeddings]
            
            logger.info(f"Encoded {len(texts)} texts into {len(embeddings_list)} vectors")
            
            return embeddings_list
            
        except Exception as e:
            logger.error(f"Encoding failed: {e}")
            raise RuntimeError(f"Failed to encode texts: {e}") from e
    
    def encode_query(self, query: str) -> List[float]:
        """
        Generate embedding for a single query string.
        
        This is used for search queries. MUST use same model as documents!
        
        Args:
            query: Query text string
            
        Returns:
            Embedding vector as list of floats
            
        Example:
            query = "What is backpropagation?"
            embedding = service.encode_query(query)
            # Returns: [0.45, -0.23, 0.67, ..., 0.12] (384 numbers)
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")
        
        # encode_texts handles single items efficiently
        embeddings = self.encode_texts([query])
        return embeddings[0]
    
    @staticmethod
    def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        """
        Calculate cosine similarity between two vectors.
        
        Cosine similarity measures the angle between vectors:
        - 1.0 = same direction (identical meaning)
        - 0.0 = perpendicular (unrelated)
        - -1.0 = opposite direction (opposite meaning)
        
        For semantic search:
        - > 0.7 = highly similar
        - 0.5-0.7 = somewhat similar
        - < 0.5 = not very similar
        
        Args:
            vec1: First vector (list of floats)
            vec2: Second vector (list of floats)
            
        Returns:
            Similarity score between -1.0 and 1.0
            
        MATH: cosine_similarity = dot(A, B) / (||A|| * ||B||)
        Since our embeddings are normalized, this simplifies to dot(A, B)
        """
        if len(vec1) != len(vec2):
            raise ValueError(
                f"Vector dimension mismatch: {len(vec1)} vs {len(vec2)}"
            )
        
        # Convert to numpy for efficient computation
        v1 = np.array(vec1)
        v2 = np.array(vec2)
        
        # If vectors are already normalized (which ours are), just compute dot product
        # Otherwise would need: dot(v1, v2) / (norm(v1) * norm(v2))
        similarity = float(np.dot(v1, v2))
        
        return similarity
    
    @staticmethod
    def cosine_similarities(
        query_embedding: List[float],
        embeddings: List[List[float]]
    ) -> List[float]:
        """
        Calculate cosine similarity between a query and multiple embeddings.
        
        More efficient than calling cosine_similarity in a loop.
        
        Args:
            query_embedding: Query vector
            embeddings: List of document vectors
            
        Returns:
            List of similarity scores
        """
        query_vec = np.array(query_embedding)
        embeddings_array = np.array(embeddings)
        
        # Matrix multiplication: fast way to compute all similarities at once
        similarities = np.dot(embeddings_array, query_vec)
        
        return similarities.tolist()
    
    def get_model_info(self) -> dict:
        """
        Get information about the loaded model.
        
        Useful for inspection and debugging.
        
        Returns:
            Dictionary with model metadata
        """
        info = {
            "model_name": self.model_name,
            "device": self.device,
            "expected_dimension": self.expected_dimension,
            "model_loaded": self._model_loaded,
            "load_error": self._load_error
        }
        
        if self._model_loaded and self._model:
            info["actual_dimension"] = self._model.get_sentence_embedding_dimension()
            info["max_seq_length"] = self._model.max_seq_length
        
        return info
    
    def test_encoding(self, text: str) -> Tuple[List[float], dict]:
        """
        Test encoding a sample text and return embedding with stats.
        
        Useful for educational inspection of how embeddings work.
        
        Args:
            text: Sample text to encode
            
        Returns:
            Tuple of (embedding vector, statistics dict)
        """
        embedding = self.encode_query(text)
        
        # Calculate statistics for learning purposes
        stats = {
            "text": text,
            "text_length": len(text),
            "embedding_dimension": len(embedding),
            "embedding_preview": embedding[:10],  # First 10 values
            "vector_norm": float(np.linalg.norm(embedding)),
            "min_value": float(min(embedding)),
            "max_value": float(max(embedding)),
            "mean_value": float(np.mean(embedding)),
            "std_value": float(np.std(embedding))
        }
        
        return embedding, stats


# Global instance - loaded once and reused
# This prevents reloading the model on every request
embedding_service = EmbeddingService()
