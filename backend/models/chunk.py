"""
Chunk model for storing processed text segments from documents.

Chunks are the fundamental unit for retrieval in RAG systems. Each chunk represents
a semantically meaningful segment of a document with metadata linking it back to
its source location.

WHY CHUNKING?
- Embedding models have input length limits (typically 512-8192 tokens)
- Smaller chunks enable more precise retrieval
- Chunks with overlap preserve context across boundaries
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship

from database import Base


class Chunk(Base):
    """
    Chunk database model.
    
    Stores individual text segments extracted from documents, along with metadata
    that enables tracing each chunk back to its source location (page, section, etc.).
    
    This metadata is crucial for:
    1. Citation: Show users where information came from
    2. Debugging: Understand retrieval behavior
    3. Learning: See how chunking affects the AI pipeline
    """
    __tablename__ = "chunks"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key to parent document
    # ON DELETE CASCADE: When document is deleted, all its chunks are deleted
    document_id = Column(
        Integer,
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Chunk content
    content = Column(Text, nullable=False)
    
    # Position information
    chunk_index = Column(Integer, nullable=False)  # 0-based index within document
    
    # Size information
    char_count = Column(Integer, nullable=False)
    token_count = Column(Integer, nullable=True)  # Can be computed later if needed
    
    # Source location metadata
    # These help users understand WHERE in the original document this chunk came from
    source_page = Column(String(50), nullable=True)  # e.g., "3" or "PAGE 3" or "3-4"
    source_section = Column(String(255), nullable=True)  # e.g., "SECTION 2: BACKPROPAGATION"
    
    # Additional metadata stored as JSON
    # Example: {"start_char": 1000, "end_char": 1500, "extraction_confidence": 0.95}
    chunk_metadata = Column(JSON, nullable=True)
    
    # STAGE 3: Embedding vector for semantic search
    # Stored as JSON array of floats (e.g., 384 dimensions for all-MiniLM-L6-v2)
    # Production systems might use pgvector or dedicated vector databases
    embedding = Column(JSON, nullable=True)
    
    # Model used to generate this embedding
    # Important: queries must use same model for compatibility
    embedding_model = Column(String(100), nullable=True)
    
    # Relationship back to document
    document = relationship("Document", back_populates="chunks")
    
    def __repr__(self):
        return (
            f"<Chunk(id={self.id}, doc_id={self.document_id}, "
            f"index={self.chunk_index}, chars={self.char_count})>"
        )
    
    def to_dict(self, include_content=True, include_embedding=False):
        """
        Convert chunk to dictionary for API responses.
        
        Args:
            include_content: Whether to include full text content
            include_embedding: Whether to include embedding vector (can be large)
        """
        result = {
            "id": self.id,
            "document_id": self.document_id,
            "chunk_index": self.chunk_index,
            "char_count": self.char_count,
            "token_count": self.token_count,
            "source_page": self.source_page,
            "source_section": self.source_section,
            "chunk_metadata": self.chunk_metadata,
            "has_embedding": self.embedding is not None,
            "embedding_model": self.embedding_model
        }
        
        if include_content:
            result["content"] = self.content
            # Show preview in list views, full content in detail views
            result["content_preview"] = self.content[:200] + "..." if len(self.content) > 200 else self.content
        
        if include_embedding and self.embedding:
            result["embedding"] = self.embedding
            result["embedding_dimension"] = len(self.embedding) if isinstance(self.embedding, list) else None
            
        return result
