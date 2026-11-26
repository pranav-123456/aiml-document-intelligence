"""
Database migration: Add embedding and embedding_model columns to chunks table

This migration safely adds the missing columns needed for Stage 3 (embeddings)
to the existing chunks table without losing any data.

WHAT THIS DOES:
1. Checks if columns already exist (safe to run multiple times)
2. Adds 'embedding' column (JSON type, nullable)
3. Adds 'embedding_model' column (VARCHAR(100), nullable)
4. Preserves all existing data

WHY NULLABLE:
- Existing chunks don't have embeddings yet
- They can be reprocessed later if needed
- New uploads will have embeddings automatically
"""

import sqlite3
import os
import sys

# Database path - must be run from backend directory
import sys
from pathlib import Path

# Get the directory where this script is located
script_dir = Path(__file__).parent
DB_PATH = script_dir / "researchmate.db"

def check_column_exists(cursor, table_name, column_name):
    """Check if a column exists in a table."""
    cursor.execute(f'PRAGMA table_info({table_name})')
    columns = cursor.fetchall()
    column_names = [col[1] for col in columns]
    return column_name in column_names

def migrate():
    """Run the migration."""
    if not os.path.exists(DB_PATH):
        print(f"❌ Database not found at: {DB_PATH}")
        return False
    
    print(f"📊 Database: {os.path.abspath(DB_PATH)}")
    print(f"📏 Size: {os.path.getsize(DB_PATH)} bytes")
    
    # Connect to database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Check current schema
        print("\n" + "="*60)
        print("CURRENT SCHEMA")
        print("="*60)
        cursor.execute('PRAGMA table_info(chunks)')
        columns = cursor.fetchall()
        print("Existing columns:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # Check data counts
        cursor.execute("SELECT COUNT(*) FROM documents")
        doc_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM chunks")
        chunk_count = cursor.fetchone()[0]
        print(f"\nCurrent data:")
        print(f"  Documents: {doc_count}")
        print(f"  Chunks: {chunk_count}")
        
        # Check if migration needed
        print("\n" + "="*60)
        print("MIGRATION CHECK")
        print("="*60)
        
        needs_embedding = not check_column_exists(cursor, 'chunks', 'embedding')
        needs_embedding_model = not check_column_exists(cursor, 'chunks', 'embedding_model')
        
        if not needs_embedding and not needs_embedding_model:
            print("✅ All columns already exist - migration not needed")
            return True
        
        # Apply migrations
        print("\n" + "="*60)
        print("APPLYING MIGRATION")
        print("="*60)
        
        if needs_embedding:
            print("Adding 'embedding' column...")
            cursor.execute("""
                ALTER TABLE chunks 
                ADD COLUMN embedding JSON
            """)
            print("✅ Added 'embedding' column (JSON, nullable)")
        else:
            print("✓ 'embedding' column already exists")
        
        if needs_embedding_model:
            print("Adding 'embedding_model' column...")
            cursor.execute("""
                ALTER TABLE chunks 
                ADD COLUMN embedding_model VARCHAR(100)
            """)
            print("✅ Added 'embedding_model' column (VARCHAR(100), nullable)")
        else:
            print("✓ 'embedding_model' column already exists")
        
        # Commit changes
        conn.commit()
        
        # Verify migration
        print("\n" + "="*60)
        print("VERIFICATION")
        print("="*60)
        cursor.execute('PRAGMA table_info(chunks)')
        columns_after = cursor.fetchall()
        print("All columns after migration:")
        for col in columns_after:
            print(f"  - {col[1]} ({col[2]})")
        
        # Verify data integrity
        cursor.execute("SELECT COUNT(*) FROM documents")
        doc_count_after = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM chunks")
        chunk_count_after = cursor.fetchone()[0]
        
        if doc_count != doc_count_after or chunk_count != chunk_count_after:
            print(f"❌ Data count mismatch!")
            print(f"   Documents: {doc_count} -> {doc_count_after}")
            print(f"   Chunks: {chunk_count} -> {chunk_count_after}")
            return False
        
        print(f"\n✅ Data integrity verified:")
        print(f"   Documents: {doc_count_after}")
        print(f"   Chunks: {chunk_count_after}")
        
        # Check for existing chunks without embeddings
        if chunk_count_after > 0:
            cursor.execute("SELECT COUNT(*) FROM chunks WHERE embedding IS NULL")
            chunks_without_embeddings = cursor.fetchone()[0]
            if chunks_without_embeddings > 0:
                print(f"\n⚠️  Warning: {chunks_without_embeddings} existing chunks have no embeddings")
                print("   These chunks will work but won't be searchable until reprocessed")
        
        print("\n" + "="*60)
        print("✅ MIGRATION COMPLETED SUCCESSFULLY")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    print("="*60)
    print("ResearchMate AI - Database Migration")
    print("Adding embedding columns to chunks table")
    print("="*60)
    
    success = migrate()
    
    if success:
        print("\n✅ Migration successful! You can now:")
        print("   1. Start the backend: python main.py")
        print("   2. Upload documents with embeddings")
        print("   3. Existing documents remain accessible")
        sys.exit(0)
    else:
        print("\n❌ Migration failed - check errors above")
        sys.exit(1)
