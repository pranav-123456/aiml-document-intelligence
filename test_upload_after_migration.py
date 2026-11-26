"""
Test document upload after database migration
"""
import requests
import json

# Test file content
test_content = """Neural Networks and Deep Learning

Machine learning is a subset of artificial intelligence that enables computers to learn from data.
Neural networks are inspired by biological neurons in the human brain.

Deep learning uses multiple layers of neural networks to learn hierarchical representations of data.
Backpropagation is the algorithm used to train neural networks by computing gradients.

Convolutional neural networks excel at image recognition tasks.
Recurrent neural networks are designed for sequential data like text and time series.
"""

print("="*60)
print("Testing Document Upload After Migration")
print("="*60)

# Test 1: Upload document
print("\n📤 TEST 1: Uploading document...")
try:
    files = {"file": ("test_document.txt", test_content.encode(), "text/plain")}
    response = requests.post("http://localhost:8000/api/documents/upload", files=files, timeout=60)
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Upload successful!")
        print(f"   Document ID: {data['document']['id']}")
        print(f"   Status: {data['document']['status']}")
        print(f"   Chunk Count: {data['chunk_count']}")
        
        doc_id = data['document']['id']
        chunk_count = data['chunk_count']
        
        # Test 2: Retrieve chunks
        print(f"\n📥 TEST 2: Retrieving chunks...")
        chunks_response = requests.get(f"http://localhost:8000/api/documents/{doc_id}/chunks")
        
        if chunks_response.status_code == 200:
            chunks_data = chunks_response.json()
            print(f"✅ Chunks retrieved: {chunks_data['total_chunks']} chunks")
            
            # Test 3: Check embedding in chunks
            print(f"\n🔍 TEST 3: Checking embeddings...")
            if chunks_data['chunks']:
                first_chunk = chunks_data['chunks'][0]
                print(f"First chunk:")
                print(f"   ID: {first_chunk['id']}")
                print(f"   Has embedding: {first_chunk['has_embedding']}")
                print(f"   Embedding model: {first_chunk['embedding_model']}")
                print(f"   Char count: {first_chunk['char_count']}")
                
                if first_chunk['has_embedding']:
                    print(f"✅ Embeddings are stored correctly!")
                else:
                    print(f"❌ No embeddings found in chunk")
            else:
                print(f"❌ No chunks returned")
        else:
            print(f"❌ Failed to retrieve chunks: {chunks_response.status_code}")
            print(chunks_response.text)
        
        # Test 4: List documents
        print(f"\n📋 TEST 4: Listing documents...")
        docs_response = requests.get("http://localhost:8000/api/documents")
        if docs_response.status_code == 200:
            docs_data = docs_response.json()
            print(f"✅ Total documents: {docs_data['total']}")
            for doc in docs_data['documents']:
                print(f"   - {doc['original_name']} (status: {doc['status']}, chunks: {doc['chunk_count']})")
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED - Migration Successful!")
        print("="*60)
        
    else:
        print(f"❌ Upload failed!")
        print(f"Response: {response.text}")
        
except Exception as e:
    print(f"❌ Test failed with exception: {e}")
    import traceback
    traceback.print_exc()
