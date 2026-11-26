import sqlite3
import os

db_path = "backend/researchmate.db"
print(f"Checking database: {db_path}")
print(f"Absolute path: {os.path.abspath(db_path)}")
print(f"Exists: {os.path.exists(db_path)}")
print(f"Size: {os.path.getsize(db_path) if os.path.exists(db_path) else 0} bytes")

if os.path.exists(db_path) and os.path.getsize(db_path) > 0:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n=== CHUNKS TABLE SCHEMA ===")
    cursor.execute('PRAGMA table_info(chunks)')
    cols = cursor.fetchall()
    for col in cols:
        print(f"  {col[1]:<20} {col[2]:<15} nullable={col[3]==0}")
    
    print("\n=== DATA COUNTS ===")
    cursor.execute("SELECT COUNT(*) FROM documents")
    print(f"Documents: {cursor.fetchone()[0]}")
    cursor.execute("SELECT COUNT(*) FROM chunks")
    print(f"Chunks: {cursor.fetchone()[0]}")
    
    conn.close()
