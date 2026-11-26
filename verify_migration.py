"""
Final verification of database migration
"""
import sqlite3
import json

db_path = "backend/researchmate.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("="*60)
print("DATABASE MIGRATION VERIFICATION")
print("="*60)

# Check schema
print("\n📋 CHUNKS TABLE SCHEMA:")
cursor.execute('PRAGMA table_info(chunks)')
cols = cursor.fetchall()
for col in cols:
    marker = "✨ NEW" if col[1] in ['embedding', 'embedding_model'] else ""
    print(f"  {col[1]:<25} {col[2]:<15} {marker}")

# Check data
print("\n📊 DATABASE CONTENT:")
cursor.execute("SELECT COUNT(*) FROM documents")
doc_count = cursor.fetchone()[0]
print(f"  Documents: {doc_count}")

cursor.execute("SELECT COUNT(*) FROM chunks")
chunk_count = cursor.fetchone()[0]
print(f"  Chunks: {chunk_count}")

if chunk_count > 0:
    cursor.execute("SELECT COUNT(*) FROM chunks WHERE embedding IS NOT NULL")
    chunks_with_embeddings = cursor.fetchone()[0]
    print(f"  Chunks with embeddings: {chunks_with_embeddings}")
    
    # Sample chunk
    print("\n🔍 SAMPLE CHUNK:")
    cursor.execute("SELECT id, chunk_index, char_count, has_embedding, embedding_model FROM (SELECT id, chunk_index, char_count, CASE WHEN embedding IS NULL THEN 0 ELSE 1 END as has_embedding, embedding_model FROM chunks) LIMIT 1")
    sample = cursor.fetchone()
    if sample:
        print(f"  ID: {sample[0]}")
        print(f"  Chunk Index: {sample[1]}")
        print(f"  Char Count: {sample[2]}")
        print(f"  Has Embedding: {'✅ Yes' if sample[3] else '❌ No'}")
        print(f"  Embedding Model: {sample[4]}")
        
        # Check embedding data
        cursor.execute("SELECT embedding FROM chunks WHERE id = ?", (sample[0],))
        embedding_data = cursor.fetchone()[0]
        if embedding_data:
            embedding = json.loads(embedding_data)
            print(f"  Embedding Dimension: {len(embedding)}")
            print(f"  First 5 values: {embedding[:5]}")

# Check old documents
print("\n📄 DOCUMENTS STATUS:")
cursor.execute("SELECT id, original_name, status, (SELECT COUNT(*) FROM chunks WHERE document_id = documents.id) as chunk_count FROM documents")
docs = cursor.fetchall()
for doc in docs:
    print(f"  ID {doc[0]}: {doc[1]}")
    print(f"    Status: {doc[2]}")
    print(f"    Chunks: {doc[3]}")

conn.close()

print("\n" + "="*60)
print("✅ VERIFICATION COMPLETE")
print("="*60)
