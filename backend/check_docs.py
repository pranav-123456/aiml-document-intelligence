from database import SessionLocal
from models.document import Document

db = SessionLocal()
docs = db.query(Document).all()
print(f'Documents in database: {len(docs)}')
for d in docs:
    print(f'  - ID={d.id}: {d.original_name} (status={d.status.value})')
db.close()
