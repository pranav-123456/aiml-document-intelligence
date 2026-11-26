"""
Semantic search API routes using vector similarity.

These endpoints enable users to search documents by meaning rather than keywords.
This is the foundation of RAG (Retrieval-Augmented Generation) systems.

LEARNING NOTE: Compare semantic search results to keyword search to understand
the difference. Semantic search finds conceptually related content even with
different wording.
"""

import logging
import time
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database import get_db
from models.document import Document
from services.embedding import embedding_service
from services.vector_store import vector_store
from config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


class SearchRequest(BaseModel):
    """Request model for semantic search."""
    query: str = Field(..., min_length=1, description="Search query text")
    top_k: int = Field(10, ge=1, le=100, description="Number of results to return")
    document_id: Optional[int] = Field(None, description="Optional document ID to filter results")


class SearchResultItem(BaseModel):
    """Single search result item."""
    chunk_id: int
    document_id: int
    document_name: str
    content: str
    score: float
    distance: float
    chunk_index: int
    source_page: Optional[str] = None
    source_section: Optional[str] = None


class SearchResponse(BaseModel):
    """Response model for semantic search."""
    query: str
    results: List[SearchResultItem]
    total_results: int
    search_time_ms: float
    embedding_model: str
    top_k: int


@router.post("/search/semantic", response_model=SearchResponse)
def semantic_search(
    request: SearchRequest,
    db: Session = Depends(get_db)
):
    """
    Perform semantic search across all documents or within a specific document.
    
    How it works:
    1. Encode the query into a vector using the same embedding model
    2. Search ChromaDB for similar vectors using cosine similarity
    3. Return the top-k most similar chunks with their metadata
    
    Args:
        request: Search parameters (query, top_k, optional document_id)
        
    Returns:
        Search results with similarity scores and metadata
        
    LEARNING NOTE: The score represents cosine similarity (0-1):
    - 0.9-1.0: Extremely similar (almost identical meaning)
    - 0.7-0.9: Highly similar (related concepts)
    - 0.5-0.7: Somewhat similar (loosely related)
    - 0.3-0.5: Weakly similar (may share some keywords)
    - 0.0-0.3: Not similar (unrelated content)
    
    Try searching for:
    - Exact phrases from documents (high scores)
    - Paraphrased questions (moderate-high scores)
    - Related but different topics (low scores)
    """
    try:
        start_time = time.time()
        
        # Encode query into vector
        logger.info(f"Encoding query: {request.query[:50]}...")
        query_embedding = embedding_service.encode_query(request.query)
        
        # Search vector store
        search_results = vector_store.search(
            query_embedding=query_embedding,
            top_k=request.top_k,
            filter_document_id=request.document_id
        )
        
        # Enrich results with document names from SQLite
        # We store minimal metadata in ChromaDB but full metadata in SQLite
        document_cache = {}
        enriched_results = []
        
        for result in search_results:
            # Get document name (use cache to avoid repeated queries)
            if result.document_id not in document_cache:
                doc = db.query(Document).filter(Document.id == result.document_id).first()
                if doc:
                    document_cache[result.document_id] = doc.original_name
                else:
                    document_cache[result.document_id] = f"Document {result.document_id}"
            
            enriched_results.append(SearchResultItem(
                chunk_id=result.chunk_id,
                document_id=result.document_id,
                document_name=document_cache[result.document_id],
                content=result.content,
                score=result.score,
                distance=result.distance,
                chunk_index=result.chunk_index,
                source_page=result.source_page,
                source_section=result.source_section
            ))
        
        total_time = (time.time() - start_time) * 1000
        
        return SearchResponse(
            query=request.query,
            results=enriched_results,
            total_results=len(enriched_results),
            search_time_ms=round(total_time, 2),
            embedding_model=settings.embedding_model,
            top_k=request.top_k
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Search failed: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@router.get("/search/stats")
def get_search_stats():
    """
    Get statistics about the vector store.
    
    Useful for learning and debugging:
    - How many chunks are indexed?
    - What embedding model is used?
    - Is the vector store healthy?
    
    Returns:
        Vector store statistics and health information
    """
    try:
        # Get collection info
        info = vector_store.get_collection_info()
        
        # Get health status
        health = vector_store.health_check()
        
        return {
            "collection_info": info,
            "health": health,
            "config": {
                "embedding_model": settings.embedding_model,
                "embedding_dimension": settings.embedding_dimension,
                "collection_name": settings.chroma_collection_name,
                "persist_directory": settings.chroma_persist_directory
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get search stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


@router.post("/search/experiment")
def search_experiment(
    query1: str = Query(..., description="First search query"),
    query2: str = Query(..., description="Second search query"),
    top_k: int = Query(5, ge=1, le=20, description="Results per query")
):
    """
    Compare two search queries side-by-side.
    
    This is an educational endpoint that helps understand how semantic search works.
    Try comparing:
    - Similar queries with different wording
    - Related vs unrelated queries
    - Specific vs general queries
    
    Args:
        query1: First search query
        query2: Second search query
        top_k: Number of results per query
        
    Returns:
        Side-by-side comparison of search results
    """
    try:
        # Encode both queries
        emb1 = embedding_service.encode_query(query1)
        emb2 = embedding_service.encode_query(query2)
        
        # Calculate similarity between the two queries
        query_similarity = embedding_service.cosine_similarity(emb1, emb2)
        
        # Search for both queries
        results1 = vector_store.search(emb1, top_k=top_k)
        results2 = vector_store.search(emb2, top_k=top_k)
        
        # Find overlapping chunks
        chunk_ids_1 = {r.chunk_id for r in results1}
        chunk_ids_2 = {r.chunk_id for r in results2}
        overlap = chunk_ids_1 & chunk_ids_2
        
        return {
            "query1": query1,
            "query2": query2,
            "query_similarity": round(query_similarity, 4),
            "query_similarity_explanation": (
                "High similarity (>0.7) means queries have similar meaning. "
                "Low similarity (<0.3) means queries are about different topics."
            ),
            "results1": [
                {
                    "chunk_id": r.chunk_id,
                    "score": round(r.score, 4),
                    "content_preview": r.content[:150] + "..." if len(r.content) > 150 else r.content,
                    "in_both": r.chunk_id in overlap
                }
                for r in results1
            ],
            "results2": [
                {
                    "chunk_id": r.chunk_id,
                    "score": round(r.score, 4),
                    "content_preview": r.content[:150] + "..." if len(r.content) > 150 else r.content,
                    "in_both": r.chunk_id in overlap
                }
                for r in results2
            ],
            "overlapping_chunks": len(overlap),
            "overlap_percentage": round(len(overlap) / top_k * 100, 1) if top_k > 0 else 0
        }
        
    except Exception as e:
        logger.error(f"Search experiment failed: {e}")
        raise HTTPException(status_code=500, detail=f"Experiment failed: {str(e)}")
