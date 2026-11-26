"""
Embedding inspection and testing API routes.

These endpoints help understand how embeddings work - crucial for learning!

LEARNING ENDPOINTS:
1. /info - See model details, dimensions, status
2. /inspect - Encode sample text and see the resulting vector
3. /similarity - Demonstrate similarity between texts
4. /experiment - Run educational similarity experiment
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import logging

from services.embedding import embedding_service

router = APIRouter()
logger = logging.getLogger(__name__)


class InspectRequest(BaseModel):
    """Request model for text inspection."""
    text: str


class SimilarityRequest(BaseModel):
    """Request model for similarity calculation."""
    text1: str
    text2: str


class ExperimentRequest(BaseModel):
    """Request model for similarity experiment."""
    related_text1: str
    related_text2: str
    unrelated_text: str


@router.get("/embeddings/info")
def get_embedding_info():
    """
    Get information about the embedding model.
    
    Returns:
        Model name, dimensions, device, load status
        
    LEARNING USE: See what model is being used and verify it loaded correctly.
    """
    try:
        info = embedding_service.get_model_info()
        return {
            "status": "ready" if info["model_loaded"] else "not_loaded",
            "model_info": info
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "model_info": embedding_service.get_model_info()
        }


@router.post("/embeddings/inspect")
def inspect_text(request: InspectRequest):
    """
    Encode a sample text and return embedding with statistics.
    
    This endpoint helps you SEE what an embedding looks like!
    
    Args:
        text: Sample text to encode
        
    Returns:
        - Full embedding vector (384 numbers)
        - Preview of first 10 values
        - Statistics (min, max, mean, std)
        - Vector norm (should be ~1.0 for normalized vectors)
        
    LEARNING USE:
    - Try similar texts - see how their embeddings compare
    - Try different texts - see how embeddings differ
    - Understand that embeddings are just arrays of numbers
    """
    if not request.text or not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    try:
        embedding, stats = embedding_service.test_encoding(request.text)
        
        return {
            "text": request.text,
            "embedding_full": embedding,
            "embedding_preview": stats["embedding_preview"],
            "statistics": {
                "dimension": stats["embedding_dimension"],
                "text_length": stats["text_length"],
                "vector_norm": stats["vector_norm"],
                "min_value": stats["min_value"],
                "max_value": stats["max_value"],
                "mean_value": stats["mean_value"],
                "std_value": stats["std_value"]
            },
            "explanation": {
                "what_is_this": "This embedding is a numerical representation of your text",
                "dimension": f"{stats['embedding_dimension']} numbers capture the semantic meaning",
                "normalized": "Vector norm ~1.0 means it's normalized for cosine similarity",
                "values_range": "Values typically range from -1 to 1"
            }
        }
    except Exception as e:
        logger.error(f"Inspection failed: {e}")
        raise HTTPException(status_code=500, detail=f"Embedding failed: {str(e)}")


@router.post("/embeddings/similarity")
def calculate_similarity(request: SimilarityRequest):
    """
    Calculate cosine similarity between two texts.
    
    This shows how similar two pieces of text are according to the model.
    
    Args:
        text1: First text
        text2: Second text
        
    Returns:
        - Similarity score (-1 to 1)
        - Embeddings for both texts
        - Interpretation of the score
        
    LEARNING USE:
    - Compare "cat" vs "feline" - should be high similarity
    - Compare "cat" vs "python programming" - should be low
    - Understand what similarity scores mean in practice
    
    SIMILARITY INTERPRETATION:
    - > 0.7: Highly similar (nearly same meaning)
    - 0.5-0.7: Somewhat similar (related topics)
    - 0.3-0.5: Loosely related
    - < 0.3: Not similar (different topics)
    """
    if not request.text1.strip() or not request.text2.strip():
        raise HTTPException(status_code=400, detail="Both texts must be non-empty")
    
    try:
        # Encode both texts
        emb1 = embedding_service.encode_query(request.text1)
        emb2 = embedding_service.encode_query(request.text2)
        
        # Calculate similarity
        similarity = embedding_service.cosine_similarity(emb1, emb2)
        
        # Interpret similarity
        if similarity > 0.7:
            interpretation = "Highly similar - these texts have very similar meanings"
        elif similarity > 0.5:
            interpretation = "Somewhat similar - related topics or concepts"
        elif similarity > 0.3:
            interpretation = "Loosely related - some overlap but mostly different"
        else:
            interpretation = "Not similar - these texts are about different things"
        
        return {
            "text1": request.text1,
            "text2": request.text2,
            "similarity": similarity,
            "interpretation": interpretation,
            "embeddings": {
                "text1_embedding_preview": emb1[:10],
                "text2_embedding_preview": emb2[:10],
                "dimension": len(emb1)
            },
            "explanation": {
                "what_is_similarity": "Cosine similarity measures angle between vectors",
                "range": "Values range from -1 (opposite) to 1 (identical)",
                "search_use": "In semantic search, we find chunks with highest similarity to query"
            }
        }
    except Exception as e:
        logger.error(f"Similarity calculation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Similarity calculation failed: {str(e)}")


@router.post("/embeddings/experiment")
def run_similarity_experiment(request: ExperimentRequest):
    """
    Run an educational experiment showing similarity in action.
    
    Encodes 3 texts:
    - Two that should be semantically similar
    - One that should be unrelated
    
    Then shows all pairwise similarities to demonstrate:
    - Similar texts have high similarity scores
    - Unrelated texts have low similarity scores
    
    This is the CORE of semantic search!
    
    Example:
        related_text1: "Neural networks learn from data"
        related_text2: "Machine learning models are trained on datasets"
        unrelated_text: "Recipe for chocolate chip cookies"
        
        Expected results:
        - related_text1 ↔ related_text2: HIGH similarity
        - related_text1 ↔ unrelated_text: LOW similarity
        - related_text2 ↔ unrelated_text: LOW similarity
    """
    texts = [request.related_text1, request.related_text2, request.unrelated_text]
    labels = ["Related Text 1", "Related Text 2", "Unrelated Text"]
    
    if any(not t.strip() for t in texts):
        raise HTTPException(status_code=400, detail="All texts must be non-empty")
    
    try:
        # Encode all texts
        embeddings = embedding_service.encode_texts(texts)
        
        # Calculate all pairwise similarities
        sim_1_2 = embedding_service.cosine_similarity(embeddings[0], embeddings[1])
        sim_1_3 = embedding_service.cosine_similarity(embeddings[0], embeddings[2])
        sim_2_3 = embedding_service.cosine_similarity(embeddings[1], embeddings[2])
        
        return {
            "texts": {
                "related_1": request.related_text1,
                "related_2": request.related_text2,
                "unrelated": request.unrelated_text
            },
            "similarities": {
                "related_1_vs_related_2": {
                    "score": sim_1_2,
                    "expected": "HIGH (these should be similar)"
                },
                "related_1_vs_unrelated": {
                    "score": sim_1_3,
                    "expected": "LOW (these should be different)"
                },
                "related_2_vs_unrelated": {
                    "score": sim_2_3,
                    "expected": "LOW (these should be different)"
                }
            },
            "analysis": {
                "related_pair_similarity": sim_1_2,
                "related_vs_unrelated_avg": (sim_1_3 + sim_2_3) / 2,
                "ratio": sim_1_2 / ((sim_1_3 + sim_2_3) / 2) if (sim_1_3 + sim_2_3) > 0 else "N/A",
                "conclusion": (
                    f"Related texts similarity ({sim_1_2:.3f}) is "
                    f"{'much higher' if sim_1_2 > (sim_1_3 + sim_2_3) / 2 + 0.2 else 'similar to'} "
                    f"unrelated texts similarity ({(sim_1_3 + sim_2_3) / 2:.3f})"
                )
            },
            "learning_note": {
                "key_insight": "This is how semantic search works!",
                "explanation": (
                    "When you search for 'neural networks', the system: "
                    "(1) Converts your query to an embedding, "
                    "(2) Compares it to all document embeddings, "
                    "(3) Returns documents with highest similarity scores"
                ),
                "why_it_works": (
                    "Similar texts have nearby vectors in high-dimensional space. "
                    "Cosine similarity measures how 'close' vectors are."
                )
            }
        }
    except Exception as e:
        logger.error(f"Experiment failed: {e}")
        raise HTTPException(status_code=500, detail=f"Experiment failed: {str(e)}")
