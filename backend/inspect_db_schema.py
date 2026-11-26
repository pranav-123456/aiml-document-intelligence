"""
Inspect the actual SQLite database schema
"""
import sqlite3
import os

db_path = "researchmate.db"

if not os.path.exists(db_path):
    print(f"❌ Database not found at: {db_path}")
    exit(1)

print(f"✅ Database found at: {os.path.abspath(db_path)}")
print(f"📊 Database size: {os.path.getsize(db_path)} bytes")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("\n" + "="*60)
print("DOCUMENTS TABLE SCHEMA")
print("="*60)
cursor.execute('PRAGMA table_info(documents)')
docs_cols = cursor.fetchall()
for col in docs_cols:
    print(f"  {col[1]:<25} {col[2]:<15} nullable={col[3]==0}  default={col[4]}")

print("\n" + "="*60)
print("CHUNKS TABLE SCHEMA")
print("="*60)
cursor.execute('PRAGMA table_info(chunks)')
chunks_cols = cursor.fetchall()
if chunks_cols:
    for col in chunks_cols:
        print(f"  {col[1]:<25} {col[2]:<15} nullable={col[3]==0}  default={col[4]}")
else:
    print("  ⚠️ No chunks table found!")

print("\n" + "="*60)
print("DATABASE CONTENT")
print("="*60)
cursor.execute("SELECT COUNT(*) FROM documents")
doc_count = cursor.fetchone()[0]
print(f"Documents: {doc_count}")

if chunks_cols:
    cursor.execute("SELECT COUNT(*) FROM chunks")
    chunk_count = cursor.fetchone()[0]
    print(f"Chunks: {chunk_count}")
    
    if chunk_count > 0:
        print("\n" + "="*60)
        print("SAMPLE CHUNK INSPECTION")
        print("="*60)
        cursor.execute("SELECT * FROM chunks LIMIT 1")
        sample = cursor.fetchone()
        if sample:
            col_names = [desc[0] for desc in cursor.description]
            for name, value in zip(col_names, sample):
                val_str = str(value)[:100] if value else "NULL"
                print(f"  {name}: {val_str}")

conn.close()

print("\n" + "="*60)
print("EXPECTED COLUMNS (from Chunk model)")
print("="*60)
expected_cols = [
    "id",
    "document_id", 
    "content",
    "chunk_index",
    "char_count",
    "token_count",
    "source_page",
    "source_section",
    "chunk_metadata",
    "embedding",
    "embedding_model"
]
for col in expected_cols:
    print(f"  - {col}")

print("\n" + "="*60)
print("MISSING COLUMNS")
print("="*60)
existing_col_names = [col[1] for col in chunks_cols]
missing = [col for col in expected_cols if col not in existing_col_names]
if missing:
    for col in missing:
        print(f"  ❌ {col}")
else:
    print("  ✅ All columns present")
