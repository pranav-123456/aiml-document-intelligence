print("Test B: Importing transformers...")
import transformers
print("✅ Transformers import successful")

print("\nTest C: Importing SentenceTransformer...")
from sentence_transformers import SentenceTransformer
print("✅ SentenceTransformer import successful")

print("\nTest D: Importing embedding service...")
from services.embedding import EmbeddingService, embedding_service
print("✅ Embedding service import successful")

print("\n" + "="*60)
print("ALL IMPORTS SUCCESSFUL!")
print("="*60)
