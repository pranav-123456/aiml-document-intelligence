"""
Document management API routes.

These endpoints handle the full document lifecycle:
1. Upload and validation
2. Text extraction and chunking
3. Listing and inspection
4. Deletion

LEARNING NOTE: This is where the document processing pipeline is orchestrated.
Each uploaded file goes through: validation → storage → extraction → chunking → database storage.
"""

import json
import logging
from typing import List
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime

from database import get_db
from models.document import Document, DocumentStatus
from models.chunk import Chunk
from services.file_storage import file_storage
from services.document_processor import document_processor
from services.chunker import chunker
from services.embedding import embedding_service
from services.vector_store import vector_store, ChunkData
from config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/documents/upload")
def upload_document(  # Changed from async to sync
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process a document.
    
    Steps:
    1. Validate file (size, extension, content)
    2. Save file with secure UUID-based name
    3. Extract text from document
    4. Split into chunks
    5. Store document and chunks in database
    
    Returns:
        Document metadata including processing status
    """
    try:
        # Read file content (sync for compatibility with TestClient)
        file_content = file.file.read()
        file_size = len(file_content)
        
        # Validate file
        is_valid, error_msg = file_storage.validate_file(
            file.filename,
            file_size,
            file_content[:1024]  # First 1KB for content type detection
        )
        
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Save file with secure name
        storage_filename, file_type = file_storage.save_file(file_content, file.filename)
        
        # Create database record
        document = Document(
            filename=storage_filename,
            original_name=file.filename,
            file_type=file_type,
            file_size=file_size,
            status=DocumentStatus.PROCESSING
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        try:
            # Extract text
            file_path = file_storage.get_file_path(storage_filename)
            text_content, extraction_metadata = document_processor.extract_text(
                file_path, file_type
            )
            
            # Extract structure markers for chunking
            structure_markers = document_processor.extract_structure_markers(text_content)
            
            # Create chunks
            chunks_data = chunker.chunk_text(text_content, structure_markers)
            
            # STAGE 3: Generate embeddings for all chunks
            # LEARNING NOTE: We encode all chunks in a batch for efficiency
            # Each chunk becomes a 384-dimensional vector that captures its semantic meaning
            try:
                chunk_texts = [chunk_text for chunk_text, _ in chunks_data]
                embeddings = embedding_service.encode_texts(chunk_texts)
                logger.info(f"Generated {len(embeddings)} embeddings for document")
            except Exception as e:
                # If embedding fails, we still keep the document/chunks
                # but mark that embeddings are missing
                logger.warning(f"Embedding generation failed: {e}")
                embeddings = [None] * len(chunks_data)
            
            # Store chunks in database with embeddings
            db_chunks = []
            for idx, ((chunk_text, chunk_metadata), embedding) in enumerate(zip(chunks_data, embeddings)):
                # Ensure embedding is JSON-serializable (convert any numpy types to Python native types)
                # embedding could be None or a list of floats
                if embedding is not None:
                    # Ensure it's a plain Python list of plain Python floats
                    embedding_json = [float(x) for x in embedding]
                else:
                    embedding_json = None
                
                chunk = Chunk(
                    document_id=document.id,
                    content=chunk_text,
                    chunk_index=chunk_metadata.chunk_index,
                    char_count=chunk_metadata.char_count,
                    source_page=chunk_metadata.source_page,
                    source_section=chunk_metadata.source_section,
                    chunk_metadata=chunk_metadata.to_dict(),
                    embedding=embedding_json,
                    embedding_model=settings.embedding_model if embedding else None
                )
                db.add(chunk)
                db_chunks.append(chunk)
            
            # Update document with extracted text and metadata
            document.text_content = text_content
            document.processing_metadata = json.dumps(extraction_metadata)
            document.status = DocumentStatus.READY
            document.processed_date = datetime.now()
            
            db.commit()
            db.refresh(document)
            
            # Refresh all chunks to get their IDs
            for chunk in db_chunks:
                db.refresh(chunk)
            
            # STAGE 4: Add chunks to vector store (ChromaDB)
            # This enables fast semantic search
            try:
                chunk_data_list = []
                for chunk in db_chunks:
                    if chunk.embedding:  # Only add chunks with embeddings
                        chunk_data_list.append(ChunkData(
                            chunk_id=chunk.id,
                            document_id=chunk.document_id,
                            content=chunk.content,
                            embedding=chunk.embedding,
                            filename=document.original_name,
                            chunk_index=chunk.chunk_index,
                            source_page=chunk.source_page,
                            source_section=chunk.source_section,
                            embedding_model=chunk.embedding_model
                        ))
                
                if chunk_data_list:
                    added_count = vector_store.add_chunks(chunk_data_list)
                    logger.info(f"Added {added_count} chunks to vector store")
                else:
                    logger.warning("No chunks with embeddings to add to vector store")
                    
            except Exception as e:
                # Log error but don't fail the upload
                # Vector store can be rebuilt from SQLite later
                logger.error(f"Failed to add chunks to vector store: {e}")
            
            return {
                "message": "Document uploaded and processed successfully",
                "document": document.to_dict(),
                "chunk_count": len(chunks_data)
            }
            
        except Exception as e:
            # Processing failed - update document status
            logger.error(f"Document processing failed: {e}")
            logger.error(f"Exception type: {type(e).__name__}")
            import traceback
            logger.error(f"Traceback:\n{traceback.format_exc()}")
            
            document.status = DocumentStatus.FAILED
            document.error_message = str(e)
            db.commit()
            raise HTTPException(
                status_code=500,
                detail=f"Failed to process document: {str(e)}"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/documents")
def list_documents(
    status: str = Query(None, description="Filter by status"),
    db: Session = Depends(get_db)
):
    """
    List all documents with optional status filter.
    
    Returns:
        List of document metadata (without full content)
    """
    query = db.query(Document)
    
    if status:
        try:
            status_enum = DocumentStatus(status.lower())
            query = query.filter(Document.status == status_enum)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {status}")
    
    documents = query.order_by(Document.upload_date.desc()).all()
    
    return {
        "documents": [doc.to_dict() for doc in documents],
        "total": len(documents)
    }


@router.get("/documents/{document_id}")
def get_document(document_id: int, db: Session = Depends(get_db)):
    """
    Get detailed document information including extraction summary.
    
    This endpoint provides:
    - Document metadata
    - Extraction statistics (char count, page count, etc.)
    - Chunk summary (count, sizes)
    - Sample chunks for inspection
    
    LEARNING NOTE: This is crucial for understanding how the document was processed.
    Students can see exactly how their document was split and what metadata was preserved.
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Get chunk statistics
    chunks = document.chunks.all()
    
    chunk_stats = {
        "total_chunks": len(chunks),
        "total_chars": sum(c.char_count for c in chunks),
        "avg_chunk_size": sum(c.char_count for c in chunks) / len(chunks) if chunks else 0,
        "pages_found": len(set(c.source_page for c in chunks if c.source_page)),
        "sections_found": len(set(c.source_section for c in chunks if c.source_section))
    }
    
    # Get sample chunks (first 3)
    sample_chunks = [chunk.to_dict() for chunk in chunks[:3]]
    
    # Parse extraction metadata
    extraction_metadata = {}
    if document.processing_metadata:
        try:
            extraction_metadata = json.loads(document.processing_metadata)
        except:
            pass
    
    return {
        "document": document.to_dict(include_content=False),
        "extraction_metadata": extraction_metadata,
        "chunk_stats": chunk_stats,
        "sample_chunks": sample_chunks
    }


@router.get("/documents/{document_id}/chunks")
def get_document_chunks(
    document_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """
    Get chunks for a document with pagination.
    
    This allows inspecting all chunks without overwhelming the response.
    Important for educational purposes - see exactly how document was split.
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Get paginated chunks
    chunks_query = db.query(Chunk).filter(Chunk.document_id == document_id).order_by(Chunk.chunk_index)
    total = chunks_query.count()
    chunks = chunks_query.offset(skip).limit(limit).all()
    
    return {
        "document_id": document_id,
        "document_name": document.original_name,
        "total_chunks": total,
        "returned": len(chunks),
        "skip": skip,
        "limit": limit,
        "chunks": [chunk.to_dict() for chunk in chunks]
    }


@router.delete("/documents/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    """
    Delete a document and all associated data.
    
    This removes:
    1. Document record from database
    2. All associated chunks (cascade delete)
    3. Physical file from storage
    4. Vectors from ChromaDB (Stage 4)
    
    SAFETY: Cascading delete is configured in the model relationships,
    so all chunks are automatically deleted when the document is deleted.
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Store info for response
    original_name = document.original_name
    storage_filename = document.filename
    
    # STAGE 4: Delete from vector store first
    try:
        deleted_count = vector_store.delete_by_document_id(document_id)
        logger.info(f"Deleted {deleted_count} chunks from vector store")
    except Exception as e:
        logger.error(f"Failed to delete from vector store: {e}")
        # Continue with deletion even if vector store fails
    
    # Delete from database (chunks deleted automatically via cascade)
    db.delete(document)
    db.commit()
    
    # Delete physical file
    file_deleted = file_storage.delete_file(storage_filename)
    
    return {
        "message": f"Document '{original_name}' deleted successfully",
        "file_deleted": file_deleted
    }
