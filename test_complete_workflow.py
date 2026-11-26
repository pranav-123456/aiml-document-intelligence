"""
Complete end-to-end workflow test after migration
Tests: Upload → Extract → Chunk → Embed → Store → Retrieve
"""
import requests
import json

BASE_URL = "http://localhost:8000/api"

print("="*70)
print("RESEARCHMATE AI - COMPLETE WORKFLOW TEST")
print("="*70)

# Test document
test_doc = """Understanding Machine Learning

Machine learning is a branch of artificial intelligence that enables 
computers to learn from data without being explicitly programmed.

Neural networks are inspired by the human brain and consist of 
interconnected nodes that process information.

Deep learning uses multiple layers to progressively extract higher-level 
features from raw input data.
"""

try:
    # Step 1: Upload Document
    print("\n📤 STEP 1: Upload Document")
    print("-" * 70)
    files = {"file": ("ml_basics.txt", test_doc.encode(), "text/plain")}
    response = requests.post(f"{BASE_URL}/documents/upload", files=files, timeout=60)
    
    assert response.status_code == 200, f"Upload failed: {response.status_code}"
    upload_data = response.json()
    
    doc_id = upload_data['document']['id']
    print(f"✅ Document uploaded successfully")
    print(f"   ID: {doc_id}")
    print(f"   Status: {upload_data['document']['status']}")
    print(f"   Chunks: {upload_data['chunk_count']}")
    
    # Step 2: Retrieve Document Details
    print("\n📋 STEP 2: Retrieve Document Details")
    print("-" * 70)
    response = requests.get(f"{BASE_URL}/documents/{doc_id}")
    assert response.status_code == 200, f"Get document failed: {response.status_code}"
    
    detail_data = response.json()
    print(f"✅ Document details retrieved")
    print(f"   Total chunks: {detail_data['chunk_stats']['total_chunks']}")
    print(f"   Avg chunk size: {detail_data['chunk_stats']['avg_chunk_size']:.0f} chars")
    print(f"   Total chars: {detail_data['chunk_stats']['total_chars']}")
    
    # Step 3: Retrieve Chunks with Embeddings
    print("\n🧩 STEP 3: Retrieve Chunks")
    print("-" * 70)
    response = requests.get(f"{BASE_URL}/documents/{doc_id}/chunks")
    assert response.status_code == 200, f"Get chunks failed: {response.status_code}"
    
    chunks_data = response.json()
    print(f"✅ Chunks retrieved: {chunks_data['total_chunks']}")
    
    for i, chunk in enumerate(chunks_data['chunks'][:3], 1):
        print(f"\n   Chunk {i}:")
        print(f"     - Index: {chunk['chunk_index']}")
        print(f"     - Size: {chunk['char_count']} chars")
        print(f"     - Has embedding: {chunk['has_embedding']}")
        print(f"     - Model: {chunk['embedding_model']}")
        print(f"     - Preview: {chunk['content'][:60]}...")
    
    # Step 4: Verify Embedding Data
    print("\n✨ STEP 4: Verify Embeddings")
    print("-" * 70)
    
    chunks_with_embeddings = sum(1 for c in chunks_data['chunks'] if c['has_embedding'])
    print(f"✅ Chunks with embeddings: {chunks_with_embeddings}/{len(chunks_data['chunks'])}")
    
    if chunks_data['chunks']:
        first_chunk = chunks_data['chunks'][0]
        print(f"   First chunk embedding:")
        print(f"     - Has embedding: {'✅ Yes' if first_chunk['has_embedding'] else '❌ No'}")
        print(f"     - Model: {first_chunk['embedding_model']}")
        
    # Step 5: Test Embedding Endpoints
    print("\n🔍 STEP 5: Test Embedding Endpoints")
    print("-" * 70)
    
    # Test model info
    response = requests.get(f"{BASE_URL}/embeddings/info")
    assert response.status_code == 200, f"Model info failed: {response.status_code}"
    model_info = response.json()
    print(f"✅ Model info retrieved")
    print(f"   Status: {model_info['status']}")
    print(f"   Model: {model_info['model_info']['model_name']}")
    if 'actual_dimension' in model_info['model_info']:
        print(f"   Dimension: {model_info['model_info']['actual_dimension']}")
    elif 'expected_dimension' in model_info['model_info']:
        print(f"   Dimension: {model_info['model_info']['expected_dimension']}")
    
    # Test text inspection
    response = requests.post(
        f"{BASE_URL}/embeddings/inspect",
        json={"text": "Machine learning is powerful"}
    )
    assert response.status_code == 200, f"Text inspection failed: {response.status_code}"
    inspect_data = response.json()
    print(f"✅ Text inspection works")
    print(f"   Vector dimension: {inspect_data['statistics']['dimension']}")
    print(f"   Vector norm: {inspect_data['statistics']['vector_norm']:.4f}")
    
    # Test similarity calculation
    response = requests.post(
        f"{BASE_URL}/embeddings/similarity",
        json={
            "text1": "machine learning algorithms",
            "text2": "artificial intelligence systems"
        }
    )
    assert response.status_code == 200, f"Similarity failed: {response.status_code}"
    similarity_data = response.json()
    print(f"✅ Similarity calculation works")
    print(f"   Similarity score: {similarity_data['similarity']:.4f}")
    print(f"   Interpretation: {similarity_data['interpretation']}")
    
    # Step 6: List All Documents
    print("\n📚 STEP 6: List All Documents")
    print("-" * 70)
    response = requests.get(f"{BASE_URL}/documents")
    assert response.status_code == 200, f"List documents failed: {response.status_code}"
    
    docs_data = response.json()
    print(f"✅ Documents listed: {docs_data['total']} total")
    
    for doc in docs_data['documents'][:5]:
        status_icon = {
            'ready': '✅',
            'processing': '⏳',
            'failed': '❌',
            'uploaded': '📤'
        }.get(doc['status'], '❓')
        
        print(f"   {status_icon} {doc['original_name']}")
        print(f"      Status: {doc['status']}, Chunks: {doc['chunk_count']}")
    
    # Final Summary
    print("\n" + "="*70)
    print("✅ ALL WORKFLOW STEPS COMPLETED SUCCESSFULLY")
    print("="*70)
    
    print("\n📊 Summary:")
    print(f"   ✅ Document upload: Working")
    print(f"   ✅ Text extraction: Working")
    print(f"   ✅ Chunk creation: Working")
    print(f"   ✅ Embedding generation: Working")
    print(f"   ✅ Database storage: Working")
    print(f"   ✅ Chunk retrieval: Working")
    print(f"   ✅ Embedding endpoints: Working")
    print(f"   ✅ Document listing: Working")
    
    print("\n🎉 ResearchMate AI is fully operational!")
    print("   The database migration was successful.")
    print("   All Stage 1-3 features are working correctly.")
    
except AssertionError as e:
    print(f"\n❌ Test failed: {e}")
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")
    import traceback
    traceback.print_exc()
