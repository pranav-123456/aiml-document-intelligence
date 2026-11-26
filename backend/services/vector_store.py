"""
Vector store service using ChromaDB for semantic search.

WHAT IS A VECTOR STORE?
A vector store (or vector database) is optimized for storing and searching
high-dimensional vectors (embeddings). It enables fast similarity search across
millions of vectors using specialized indexing techniques.

WHY CHROMADB?
- Persistent storage with simple API
- Built-in support for filtering and metadata
- Perfect for learning - easy to inspect and understand
- Production-ready when needed

ARCHITECTURE:
- ChromaDB stores: embeddings, chunk text, and minimal metadata
- SQLite stores: full metadata, relationships, document status
- ChromaDB is rebuilt from SQLite if needed (SQLite is source of truth)

KEY CONCEPTS:
1. Collection: Named container for related vectors (we use "researchmate_chunks")
2. Distance Metric: Cosine similarity (default) - measures angle between vectors
3. Metadata Filtering: Filter results by document_id, source_page, etc.
4. Top-K Search: Return K most similar results
"""

import logging
import time
from typing import List, Dict, Optional, Any
from dataclasses import dataclass

import chromadb
from chromadb.config import Settings

from config import settings

logger = logging.getLogger(__name__)


@dataclass
class ChunkData:
    """Data structure for a chunk to be added to vector store."""
    chunk_id: int
    document_id: int
    content: str
    embedding: List[float]
    filename: str
    chunk_index: int
    source_page: Optional[str] = None
    source_section: Optional[str] = None
    embedding_model: Optional[str] = None


@dataclass
class SearchResult:
    """Search result with metadata."""
    chunk_id: int
    document_id: int
    content: str
    score: float  # Cosine similarity (0-1, higher is better)
    distance: float  # ChromaDB distance (lower is better for cosine)
    filename: str
    chunk_index: int
    source_page: Optional[str] = None
    source_section: Optional[str] = None


class VectorStore:
    """
    Service for storing and searching text embeddings using ChromaDB.
    
    This service provides semantic search capabilities by:
    1. Storing chunk embeddings in a persistent ChromaDB collection
    2. Enabling fast similarity search with optional filtering
    3. Maintaining consistency with SQLite database
    
    LEARNING NOTE: This demonstrates how vector databases work in production RAG systems.
    You can inspect the collection, understand search behavior, and see how metadata
    filtering affects results.
    """
    
    def __init__(
        self,
        persist_directory: Optional[str] = None,
        collection_name: Optional[str] = None
    ):
        """
        Initialize vector store with persistent ChromaDB client.
        
        Args:
            persist_directory: Directory for persistent storage
            collection_name: Name of the collection to use
        """
        self.persist_directory = persist_directory or settings.chroma_persist_directory
        self.collection_name = collection_name or settings.chroma_collection_name
        
        self._client: Optional[chromadb.ClientAPI] = None
        self._collection: Optional[chromadb.Collection] = None
        self._initialize_client()
    
    def _initialize_client(self) -> None:
        """
        Initialize ChromaDB persistent client and get/create collection.
        
        LEARNING NOTE: ChromaDB uses a persistent client that saves data to disk.
        The collection is created if it doesn't exist, or loaded if it does.
        """
        try:
            logger.info(f"Initializing ChromaDB client at: {self.persist_directory}")
            
            # Create persistent client
            self._client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=Settings(
                    anonymized_telemetry=False,  # Disable telemetry for privacy
                    allow_reset=True  # Allow reset() for testing
                )
            )
            
            # Get or create collection
            # Using cosine distance metric (default) which works well with normalized embeddings
            self._collection = self._client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "ResearchMate AI document chunks with embeddings"}
            )
            
            logger.info(
                f"ChromaDB collection '{self.collection_name}' ready. "
                f"Current size: {self._collection.count()}"
            )
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise RuntimeError(f"ChromaDB initialization failed: {e}") from e
    
    def add_chunks(self, chunks: List[ChunkData]) -> int:
        """
        Add chunks with embeddings to the vector store.
        
        Uses upsert semantics - if a chunk_id already exists, it will be updated.
        This is useful for reprocessing documents.
        
        Args:
            chunks: List of ChunkData objects with embeddings
            
        Returns:
            Number of chunks added
            
        LEARNING NOTE: We store the full chunk text in ChromaDB so search results
        can be returned without querying SQLite. This is a common pattern in RAG systems.
        """
        if not chunks:
            logger.warning("No chunks to add")
            return 0
        
        if not self._collection:
            raise RuntimeError("Collection not initialized")
        
        try:
            # Prepare data for ChromaDB
            ids = []
            embeddings = []
            documents = []
            metadatas = []
            
            for chunk in chunks:
                # Validate embedding
                if not chunk.embedding or len(chunk.embedding) != settings.embedding_dimension:
                    logger.warning(
                        f"Skipping chunk {chunk.chunk_id}: invalid embedding "
                        f"(expected {settings.embedding_dimension} dimensions, "
                        f"got {len(chunk.embedding) if chunk.embedding else 0})"
                    )
                    continue
                
                # ChromaDB ID format: "chunk_{id}"
                ids.append(f"chunk_{chunk.chunk_id}")
                embeddings.append(chunk.embedding)
                documents.append(chunk.content)
                
                # Store metadata for filtering and display
                metadata = {
                    "chunk_id": chunk.chunk_id,
                    "document_id": chunk.document_id,
                    "chunk_index": chunk.chunk_index,
                    "filename": chunk.filename,
                    "embedding_model": chunk.embedding_model or settings.embedding_model
                }
                
                # Add optional metadata
                if chunk.source_page:
                    metadata["source_page"] = chunk.source_page
                if chunk.source_section:
                    metadata["source_section"] = chunk.source_section
                
                metadatas.append(metadata)
            
            if not ids:
                logger.warning("No valid chunks to add after validation")
                return 0
            
            # Add to collection (upsert semantics)
            self._collection.upsert(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas
            )
            
            logger.info(f"Added {len(ids)} chunks to ChromaDB collection")
            return len(ids)
            
        except Exception as e:
            logger.error(f"Failed to add chunks to ChromaDB: {e}")
            # Don't raise - allow document upload to continue even if ChromaDB fails
            # ChromaDB can be rebuilt from SQLite later
            return 0
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter_document_id: Optional[int] = None
    ) -> List[SearchResult]:
        """
        Search for similar chunks using vector similarity.
        
        Args:
            query_embedding: Query vector (must be same dimension as stored vectors)
            top_k: Number of results to return
            filter_document_id: Optional document ID to filter results
            
        Returns:
            List of SearchResult objects ordered by similarity (highest first)
            
        LEARNING NOTE: ChromaDB uses cosine distance by default.
        Distance is converted to similarity: similarity = 1 - distance
        Lower distance = higher similarity = better match
        """
        if not self._collection:
            raise RuntimeError("Collection not initialized")
        
        if len(query_embedding) != settings.embedding_dimension:
            raise ValueError(
                f"Query embedding dimension mismatch: expected {settings.embedding_dimension}, "
                f"got {len(query_embedding)}"
            )
        
        try:
            start_time = time.time()
            
            # Build filter clause if document_id specified
            where_clause = None
            if filter_document_id is not None:
                where_clause = {"document_id": filter_document_id}
            
            # Query ChromaDB
            results = self._collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_clause,
                include=["documents", "metadatas", "distances"]
            )
            
            search_time = (time.time() - start_time) * 1000  # milliseconds
            
            # Parse results
            search_results = []
            
            if results and results['ids'] and results['ids'][0]:
                for idx, chunk_id_str in enumerate(results['ids'][0]):
                    metadata = results['metadatas'][0][idx]
                    distance = results['distances'][0][idx]
                    
                    # Convert ChromaDB distance to similarity score
                    # For cosine distance: similarity = 1 - distance
                    # ChromaDB uses L2 distance for cosine, so we need to convert
                    # For normalized vectors: cosine_similarity = 1 - (distance^2 / 2)
                    # But since ChromaDB returns cosine distance directly, just invert
                    similarity = 1.0 - distance
                    
                    search_results.append(SearchResult(
                        chunk_id=metadata['chunk_id'],
                        document_id=metadata['document_id'],
                        content=results['documents'][0][idx],
                        score=similarity,
                        distance=distance,
                        filename=metadata['filename'],
                        chunk_index=metadata['chunk_index'],
                        source_page=metadata.get('source_page'),
                        source_section=metadata.get('source_section')
                    ))
            
            logger.info(
                f"Search completed in {search_time:.2f}ms, "
                f"returned {len(search_results)} results"
            )
            
            return search_results
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise RuntimeError(f"Vector search failed: {e}") from e
    
    def delete_by_document_id(self, document_id: int) -> int:
        """
        Delete all chunks for a specific document.
        
        Args:
            document_id: Document ID to delete chunks for
            
        Returns:
            Number of chunks deleted
        """
        if not self._collection:
            raise RuntimeError("Collection not initialized")
        
        try:
            # Query to get all chunk IDs for this document
            results = self._collection.get(
                where={"document_id": document_id},
                include=[]  # Only need IDs
            )
            
            if not results or not results['ids']:
                logger.info(f"No chunks found for document_id={document_id}")
                return 0
            
            # Delete the chunks
            self._collection.delete(ids=results['ids'])
            
            deleted_count = len(results['ids'])
            logger.info(f"Deleted {deleted_count} chunks for document_id={document_id}")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Failed to delete chunks for document_id={document_id}: {e}")
            # Don't raise - allow deletion to continue even if ChromaDB fails
            return 0
    
    def delete_by_chunk_ids(self, chunk_ids: List[int]) -> int:
        """
        Delete specific chunks by their IDs.
        
        Args:
            chunk_ids: List of chunk IDs to delete
            
        Returns:
            Number of chunks deleted
        """
        if not self._collection:
            raise RuntimeError("Collection not initialized")
        
        if not chunk_ids:
            return 0
        
        try:
            # Convert chunk IDs to ChromaDB IDs
            chroma_ids = [f"chunk_{cid}" for cid in chunk_ids]
            
            # Delete the chunks
            self._collection.delete(ids=chroma_ids)
            
            logger.info(f"Deleted {len(chroma_ids)} chunks")
            return len(chroma_ids)
            
        except Exception as e:
            logger.error(f"Failed to delete chunks: {e}")
            return 0
    
    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection.
        
        Useful for learning and debugging.
        
        Returns:
            Dictionary with collection statistics and metadata
        """
        if not self._collection:
            raise RuntimeError("Collection not initialized")
        
        try:
            count = self._collection.count()
            
            # Get sample data to show structure
            sample = None
            if count > 0:
                sample_results = self._collection.get(
                    limit=1,
                    include=["metadatas", "documents"]
                )
                if sample_results and sample_results['ids']:
                    sample = {
                        "id": sample_results['ids'][0],
                        "metadata": sample_results['metadatas'][0],
                        "document_preview": sample_results['documents'][0][:100] + "..."
                    }
            
            return {
                "collection_name": self.collection_name,
                "persist_directory": self.persist_directory,
                "total_chunks": count,
                "embedding_dimension": settings.embedding_dimension,
                "embedding_model": settings.embedding_model,
                "sample_chunk": sample
            }
            
        except Exception as e:
            logger.error(f"Failed to get collection info: {e}")
            raise RuntimeError(f"Failed to get collection info: {e}") from e
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check if the vector store is healthy.
        
        Returns:
            Dictionary with health status
        """
        try:
            if not self._client:
                return {"status": "unhealthy", "error": "Client not initialized"}
            
            # Try to get collection count
            count = self._collection.count() if self._collection else 0
            
            # Try a heartbeat if available
            heartbeat = None
            try:
                heartbeat = self._client.heartbeat()
            except:
                pass
            
            return {
                "status": "healthy",
                "collection_name": self.collection_name,
                "total_chunks": count,
                "heartbeat": heartbeat
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }
    
    def reset(self) -> None:
        """
        DANGEROUS: Delete all data from the collection.
        
        This is mainly for testing. Use with caution!
        """
        if not self._client:
            raise RuntimeError("Client not initialized")
        
        try:
            # Delete the collection
            self._client.delete_collection(name=self.collection_name)
            
            # Recreate empty collection
            self._collection = self._client.create_collection(
                name=self.collection_name,
                metadata={"description": "ResearchMate AI document chunks with embeddings"}
            )
            
            logger.warning(f"Collection '{self.collection_name}' has been reset")
            
        except Exception as e:
            logger.error(f"Failed to reset collection: {e}")
            raise


# Global instance - initialized once and reused
vector_store = VectorStore()
