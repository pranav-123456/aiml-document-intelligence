"""
Document model for storing uploaded research documents and their metadata.

A Document represents a single uploaded file (PDF, TXT, or Markdown) that has been
processed for text extraction. This model tracks the document's status through
the processing pipeline and stores extracted content and metadata.
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from database import Base


class DocumentStatus(str, enum.Enum):
    """
    Document processing status.
    
    - UPLOADED: File received but not yet processed
    - PROCESSING: Text extraction and chunking in progress
    - READY: Successfully processed and ready for use
    - FAILED: Processing encountered an error
    """
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class Document(Base):
    """
    Document database model.
    
    Stores metadata and extracted content from uploaded research documents.
    Each document can have multiple associated chunks (stored in Chunk model).
    """
    __tablename__ = "documents"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # File information
    filename = Column(String(255), nullable=False, index=True)  # UUID-based storage name
    original_name = Column(String(255), nullable=False)  # User's original filename
    file_type = Column(String(10), nullable=False)  # pdf, txt, md
    file_size = Column(Integer, nullable=False)  # bytes
    
    # Processing status
    status = Column(
        SQLEnum(DocumentStatus),
        default=DocumentStatus.UPLOADED,
        nullable=False,
        index=True
    )
    
    # Timestamps
    upload_date = Column(DateTime, default=func.now(), nullable=False)
    processed_date = Column(DateTime, nullable=True)
    
    # Extracted content
    # For learning purposes, we store full text in SQLite
    # Production systems might use external storage for large documents
    text_content = Column(Text, nullable=True)
    
    # Processing metadata stored as JSON-serializable text
    # Example: {"page_count": 10, "char_count": 15000, "extraction_method": "pymupdf"}
    processing_metadata = Column(Text, nullable=True)
    
    # Error information if processing failed
    error_message = Column(Text, nullable=True)
    
    # Relationship to chunks
    # When a document is deleted, all its chunks are deleted too (cascade)
    chunks = relationship(
        "Chunk",
        back_populates="document",
        cascade="all, delete-orphan",
        lazy="dynamic"  # Don't load all chunks automatically
    )
    
    def __repr__(self):
        return f"<Document(id={self.id}, name='{self.original_name}', status='{self.status}')>"
    
    def to_dict(self, include_content=False):
        """
        Convert document to dictionary for API responses.
        
        Args:
            include_content: Whether to include full text_content (can be large)
        """
        result = {
            "id": self.id,
            "filename": self.filename,
            "original_name": self.original_name,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "status": self.status.value,
            "upload_date": self.upload_date.isoformat() if self.upload_date else None,
            "processed_date": self.processed_date.isoformat() if self.processed_date else None,
            "processing_metadata": self.processing_metadata,
            "error_message": self.error_message,
            "chunk_count": self.chunks.count() if self.chunks else 0
        }
        
        if include_content and self.text_content:
            result["text_content"] = self.text_content
            
        return result
