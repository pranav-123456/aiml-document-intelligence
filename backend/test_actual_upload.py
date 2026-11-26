"""
Test actual document upload via HTTP API
"""
import requests
import os

# Test with a simple text file
test_content = """Neural Networks and Deep Learning

Machine learning is a subset of artificial intelligence that enables computers to learn from data.
Neural networks are inspired by biological neurons in the human brain.

Deep learning uses multiple layers of neural networks to learn hierarchical representations of data.
Backpropagation is the algorithm used to train neural networks by computing gradients.

Convolutional neural networks excel at image recognition tasks.
Recurrent neural networks are designed for sequential data like text and time series.
"""

# Create a temporary test file
test_file_path = "test_upload.txt"
with open(test_file_path, "w", encoding="utf-8") as f:
    f.write(test_content)

try:
    print("=== Testing Document Upload ===")
    print(f"File: {test_file_path}")
    print(f"Size: {len(test_content)} bytes")
    
    # Upload the file
    with open(test_file_path, "rb") as f:
        files = {"file": ("test_document.txt", f, "text/plain")}
        response = requests.post("http://localhost:8000/api/documents/upload", files=files)
    
    print(f"\n=== Response ===")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json() if response.headers.get('content-type') == 'application/json' else response.text}")
    
    if response.status_code == 200:
        print("\n✅ Upload successful!")
        data = response.json()
        doc_id = data["document"]["id"]
        chunk_count = data["chunk_count"]
        
        print(f"Document ID: {doc_id}")
        print(f"Chunk Count: {chunk_count}")
        print(f"Status: {data['document']['status']}")
        
        # Test retrieving chunks
        print(f"\n=== Testing Chunk Retrieval ===")
        chunks_response = requests.get(f"http://localhost:8000/api/documents/{doc_id}/chunks")
        if chunks_response.status_code == 200:
            chunks_data = chunks_response.json()
            print(f"✅ Chunks retrieved: {chunks_data['total_chunks']} chunks")
            
            # Check first chunk
            if chunks_data['chunks']:
                first_chunk = chunks_data['chunks'][0]
                print(f"\nFirst chunk:")
                print(f"  - Has embedding: {first_chunk['has_embedding']}")
                print(f"  - Embedding model: {first_chunk['embedding_model']}")
                print(f"  - Char count: {first_chunk['char_count']}")
                print(f"  - Content preview: {first_chunk['content'][:100]}...")
        else:
            print(f"❌ Failed to retrieve chunks: {chunks_response.status_code}")
    else:
        print("\n❌ Upload failed!")
        
finally:
    # Cleanup
    if os.path.exists(test_file_path):
        os.remove(test_file_path)
        print(f"\n=== Cleanup: Removed {test_file_path} ===")
