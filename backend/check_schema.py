import sqlite3

conn = sqlite3.connect('researchmate.db')
cursor = conn.cursor()

print("=== CHUNKS TABLE SCHEMA ===")
cursor.execute('PRAGMA table_info(chunks)')
for row in cursor.fetchall():
    print(f"Column {row[0]}: {row[1]} {row[2]} (nullable: {row[3]==0})")

print("\n=== DOCUMENTS TABLE SCHEMA ===")
cursor.execute('PRAGMA table_info(documents)')
for row in cursor.fetchall():
    print(f"Column {row[0]}: {row[1]} {row[2]} (nullable: {row[3]==0})")

conn.close()
