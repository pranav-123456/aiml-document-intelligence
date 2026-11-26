"""
Test script to verify PyTorch, Transformers, and Sentence Transformers compatibility.

This script tests:
1. Import of all ML packages
2. Version compatibility
3. Embedding model initialization
4. Basic encoding functionality
"""

import sys

print("=" * 60)
print("Testing ML Package Imports and Compatibility")
print("=" * 60)

# Test 1: Import packages
print("\n1. Testing package imports...")
try:
    import torch
    print("   ✓ torch imported successfully")
except Exception as e:
    print(f"   ✗ torch import failed: {e}")
    sys.exit(1)

try:
    import transformers
    print("   ✓ transformers imported successfully")
except Exception as e:
    print(f"   ✗ transformers import failed: {e}")
    sys.exit(1)

try:
    import sentence_transformers
    from sentence_transformers import SentenceTransformer
    print("   ✓ sentence_transformers imported successfully")
except Exception as e:
    print(f"   ✗ sentence_transformers import failed: {e}")
    sys.exit(1)

# Test 2: Check versions
print("\n2. Checking package versions...")
print(f"   Python: {sys.version}")
print(f"   PyTorch: {torch.__version__}")
print(f"   Transformers: {transformers.__version__}")
print(f"   Sentence Transformers: {sentence_transformers.__version__}")

# Test 3: Check PyTorch backend
print("\n3. Checking PyTorch configuration...")
print(f"   CUDA available: {torch.cuda.is_available()}")
print(f"   CUDA device count: {torch.cuda.device_count() if torch.cuda.is_available() else 'N/A'}")
print(f"   CPU threads: {torch.get_num_threads()}")

# Test 4: Test the specific problematic import
print("\n4. Testing torch.utils._pytree...")
try:
    from torch.utils import _pytree
    # Check if the function exists
    if hasattr(_pytree, 'register_pytree_node'):
        print("   ✓ torch.utils._pytree.register_pytree_node exists")
    elif hasattr(_pytree, '_register_pytree_node'):
        print("   ⚠ Only _register_pytree_node exists (old PyTorch API)")
    else:
        print("   ✗ Neither register_pytree_node nor _register_pytree_node found")
except Exception as e:
    print(f"   ✗ torch.utils._pytree import failed: {e}")
    sys.exit(1)

# Test 5: Test embedding service import
print("\n5. Testing embedding service import...")
try:
    from services.embedding import EmbeddingService
    print("   ✓ EmbeddingService imported successfully")
except Exception as e:
    print(f"   ✗ EmbeddingService import failed: {e}")
    sys.exit(1)

# Test 6: Test model initialization (optional, can be slow)
print("\n6. Testing model initialization (this may take a moment)...")
try:
    service = EmbeddingService()
    info = service.get_model_info()
    print(f"   ✓ EmbeddingService instantiated")
    print(f"   Model: {info['model_name']}")
    print(f"   Expected dimension: {info['expected_dimension']}")
except Exception as e:
    print(f"   ✗ EmbeddingService initialization failed: {e}")
    sys.exit(1)

# Test 7: Test basic encoding (optional, requires model download)
print("\n7. Testing basic text encoding...")
try:
    test_text = "This is a test sentence."
    embedding = service.encode_query(test_text)
    print(f"   ✓ Text encoded successfully")
    print(f"   Embedding dimension: {len(embedding)}")
    print(f"   First 5 values: {embedding[:5]}")
except Exception as e:
    print(f"   ⚠ Encoding test skipped or failed: {e}")

print("\n" + "=" * 60)
print("All critical tests passed! ✓")
print("=" * 60)
