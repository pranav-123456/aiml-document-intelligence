"""
Debug script to identify the exact cause of the upload failure.
"""
import sys
import traceback
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base
from models.document import Document, DocumentStatus
from models.chunk import Chunk
from services.embedding import embedding_service

# Create test database
engine = create_engine("sqlite:///test_debug.db")
Base.metadata.create_all(bind=engine)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

try:
    print("=== TEST 1: Generate sample embedding ===")
    text = "This is a test chunk for debugging"
    embeddings = embedding_service.encode_texts([text])
    embedding = embeddings[0]
    
    print(f"Embedding type: {type(embedding)}")
    print(f"Embedding length: {len(embedding)}")
    print(f"First element type: {type(embedding[0])}")
    print(f"First 5 values: {embedding[:5]}")
    
    print("\n=== TEST 2: JSON serialization ===")
    try:
        json_str = json.dumps(embedding)
        print(f"JSON serialization: SUCCESS")
        print(f"JSON length: {len(json_str)}")
    except Exception as e:
        print(f"JSON serialization: FAILED")
        print(f"Error: {e}")
        traceback.print_exc()
    
    print("\n=== TEST 3: Create document ===")
    document = Document(
        filename="test.txt",
        original_name="test.txt",
        file_type="txt",
        file_size=100,
        status=DocumentStatus.PROCESSING
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    print(f"Document created: ID={document.id}")
    
    print("\n=== TEST 4: Create chunk with embedding ===")
    chunk_metadata = {
        "chunk_index": 0,
        "char_count": len(text),
        "start_char": 0,
        "end_char": len(text)
    }
    
    try:
        chunk = Chunk(
            document_id=document.id,
            content=text,
            chunk_index=0,
            char_count=len(text),
            source_page=None,
            source_section=None,
            chunk_metadata=chunk_metadata,
            embedding=embedding,
            embedding_model="sentence-transformers/all-MiniLM-L6-v2"
        )
        db.add(chunk)
        print(f"Chunk created in memory")
        
        print("\n=== TEST 5: Commit to database ===")
        db.commit()
        print(f"Chunk committed: SUCCESS")
        
        print("\n=== TEST 6: Retrieve chunk ===")
        db.refresh(chunk)
        retrieved_chunk = db.query(Chunk).filter(Chunk.id == chunk.id).first()
        print(f"Chunk retrieved: ID={retrieved_chunk.id}")
        print(f"Retrieved embedding type: {type(retrieved_chunk.embedding)}")
        print(f"Retrieved embedding length: {len(retrieved_chunk.embedding) if retrieved_chunk.embedding else 0}")
        
        print("\n=== ALL TESTS PASSED ===")
        
    except Exception as e:
        print(f"\n=== TEST FAILED ===")
        print(f"Error: {e}")
        print(f"Error type: {type(e)}")
        traceback.print_exc()
        db.rollback()
        
except Exception as e:
    print(f"\n=== UNEXPECTED ERROR ===")
    print(f"Error: {e}")
    traceback.print_exc()
finally:
    db.close()
    
print("\n=== Cleaning up test database ===")
import os
if os.path.exists("test_debug.db"):
    os.remove("test_debug.db")
    print("Test database removed")
