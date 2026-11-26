# Stage 4: Quick Start Guide

## 🚀 How to Run ResearchMate AI with Stage 4

Follow these steps to get the complete system running with semantic search.

---

## Prerequisites

- Python 3.11 or 3.12 (NOT 3.13)
- Node.js 16+ and npm
- Windows CMD terminal

---

## Step 1: Install Backend Dependencies

```cmd
cd backend
.venv\Scripts\activate.bat
python -m pip install chromadb==0.4.22
```

**Verify Installation:**
```cmd
python -c "import chromadb; print('ChromaDB version:', chromadb.__version__)"
```

You should see: `ChromaDB version: 0.4.22`

---

## Step 2: Run Backend Tests (Optional but Recommended)

```cmd
REM Make sure you're in backend directory with venv activated
python -m pytest tests/test_vector_store.py -v
python -m pytest tests/test_search.py -v
```

**Expected Output:**
- All tests should pass (✓)
- Vector store tests: 15 passed
- Search API tests: 9 passed

If tests fail, check:
- ChromaDB installed correctly
- Python version is 3.11 or 3.12
- Virtual environment activated

---

## Step 3: Start the Backend Server

```cmd
REM From backend directory with venv activated
python main.py
```

**You should see:**
```
🚀 Starting ResearchMate AI v0.1.0
✅ Python 3.11.x detected (supported)
✅ Database initialized
🌍 Environment: development
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Keep this terminal open!** Backend is now running.

**Test Backend:**
Open browser to: http://localhost:8000/docs
You should see the FastAPI Swagger documentation.

---

## Step 4: Install Frontend Dependencies (If Not Done)

Open a **NEW** terminal:

```cmd
cd frontend
npm install
```

This installs all React dependencies.

---

## Step 5: Start the Frontend

```cmd
REM From frontend directory
npm run dev
```

**You should see:**
```
VITE v4.x.x  ready in xxx ms

➜  Local:   http://localhost:5173/
➜  Network: use --host to expose
```

**Keep this terminal open!** Frontend is now running.

---

## Step 6: Access the Application

Open browser to: **http://localhost:5173**

You should see ResearchMate AI with navigation:
- 📖 Library
- 🔍 Explore
- 🔎 Search (NEW!)
- 🎓 Study

---

## Step 7: Upload Your First Document

1. Click **Library** in navigation
2. Click **Upload Document** or drag & drop a file
3. Choose a TXT, PDF, or MD file
4. Wait for processing (status changes: Processing → Ready)
5. Document appears in list with chunk count

**What Happens Behind the Scenes:**
- Text extracted from document
- Text split into chunks (500 chars with 50 char overlap)
- Each chunk converted to 384-dim vector
- Chunks stored in SQLite
- Vectors indexed in ChromaDB (./chroma_data/)

---

## Step 8: Perform Semantic Search

1. Click **Search** in navigation
2. See statistics dashboard:
   - Indexed Chunks: (your count)
   - Embedding Model: all-MiniLM-L6-v2
   - Status: ✓ Healthy
3. Enter a query in the search box:
   - Example: "What is machine learning?"
   - Example: "explain neural networks"
   - Example: "how does training work?"
4. Adjust **Top-K slider** (how many results: 1-50)
5. Optionally **filter by document** (dropdown)
6. Click **🔍 Search**

**Results Show:**
- Rank (#1, #2, #3...)
- Document name and source page
- Similarity score with color-coded bar:
  - Green (90-100%): Extremely similar
  - Blue (70-90%): Highly similar
  - Yellow (50-70%): Somewhat similar
- Full chunk text
- Search time in milliseconds

---

## Step 9: Explore Different Queries

### Try These Experiments:

**1. Similar Queries, Different Wording:**
- "machine learning algorithms"
- "ML methods"
- "how computers learn"

**Observe**: Similar results despite different words!

**2. Specific vs General:**
- Specific: "backpropagation algorithm"
- General: "neural network training"

**Observe**: Specific gets higher scores on exact matches

**3. Document Filtering:**
- Search without filter
- Then select a document from dropdown
- Search again

**Observe**: Filtered results only from that document

**4. Top-K Impact:**
- Set top-k = 5 (fewer results)
- Set top-k = 20 (more results)

**Observe**: More results = lower minimum scores

---

## Step 10: Check ChromaDB Data

ChromaDB stores data in: `backend/chroma_data/`

```cmd
dir backend\chroma_data
```

You should see ChromaDB database files.

**To view statistics:**
- Go to Search page → see stats at top
- Or API: http://localhost:8000/api/search/stats

---

## 🎯 Verify Everything Works

### Checklist:

- [ ] Backend running on http://localhost:8000
- [ ] Frontend running on http://localhost:5173
- [ ] Can upload documents (Library page)
- [ ] Documents show "Ready" status
- [ ] Can see chunks (click "View Chunks")
- [ ] Search page loads with statistics
- [ ] Can perform semantic search
- [ ] Results show with similarity scores
- [ ] Document filtering works
- [ ] Tests pass (optional but recommended)

---

## 🐛 Troubleshooting

### Backend Won't Start

**Error: `ModuleNotFoundError: No module named 'chromadb'`**

Solution:
```cmd
cd backend
.venv\Scripts\activate.bat
python -m pip install chromadb==0.4.22
```

**Error: `Python 3.13 is not supported`**

Solution: Recreate venv with Python 3.11:
```cmd
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

### Frontend Won't Start

**Error: `Cannot find module ...`**

Solution:
```cmd
cd frontend
npm install
npm run dev
```

### No Search Results

**Problem**: Search returns 0 results

**Check**:
1. Upload documents first (Library page)
2. Wait for "Ready" status
3. Check Search stats (should show indexed chunks > 0)
4. Try broader query terms

### ChromaDB Permission Error

**Error**: Can't write to `./chroma_data`

**Solution**: Create directory manually:
```cmd
cd backend
mkdir chroma_data
```

### Port Already in Use

**Error**: `Address already in use: 8000` or `5173`

**Solution**:
- Close other instances
- Or change port in config
- Or kill process: `netstat -ano | findstr :8000`

---

## 📊 Expected Performance

### First Run:
- Embedding model download: ~90MB (one-time)
- Model loading: ~5-10 seconds
- First search: ~1-2 seconds

### Subsequent Runs:
- Model loaded from cache
- Document upload: ~1-5 seconds per document
- Search: ~50-200ms typical

### Scaling:
- Works well up to ~1000 documents
- Search speed stays constant (vector index)
- Upload time scales with document size

---

## 🎓 Learning Path

After getting it running:

1. **Upload diverse documents**
   - Try PDFs with different topics
   - Upload academic papers
   - Try markdown documentation

2. **Experiment with search**
   - Try different query styles
   - Compare specific vs general queries
   - Use document filtering

3. **Understand scores**
   - What gets 90%+ scores?
   - What gets 50-70%?
   - When are results not relevant?

4. **Read documentation**
   - `LEARNING_NOTES.md` - Vector DB concepts
   - `ARCHITECTURE.md` - System design
   - `STAGE4_SUMMARY.md` - Implementation details

5. **Explore the code**
   - `services/vector_store.py` - ChromaDB integration
   - `routes/search.py` - Search API
   - `pages/Search.tsx` - Frontend UI

---

## 🚦 System Status Commands

### Check Backend Health:
```cmd
curl http://localhost:8000/api/health
```

### Check Search Stats:
```cmd
curl http://localhost:8000/api/search/stats
```

### List Documents:
```cmd
curl http://localhost:8000/api/documents
```

### Perform Search (PowerShell):
```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8000/api/search/semantic" `
  -ContentType "application/json" `
  -Body '{"query": "machine learning", "top_k": 5}'
```

---

## 📂 Project Structure

```
ResearchMate AI/
├── backend/
│   ├── .venv/              # Python virtual environment
│   ├── chroma_data/        # ChromaDB storage (created on first run)
│   ├── uploads/            # Uploaded documents
│   ├── researchmate.db     # SQLite database
│   ├── services/
│   │   ├── vector_store.py # NEW: ChromaDB integration
│   │   └── ...
│   ├── routes/
│   │   ├── search.py       # NEW: Search API
│   │   └── ...
│   ├── tests/
│   │   ├── test_vector_store.py  # NEW
│   │   ├── test_search.py        # NEW
│   │   └── ...
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Search.tsx  # NEW: Search page
│   │   │   └── ...
│   │   └── ...
│   └── package.json
└── docs/
    └── LEARNING_NOTES.md   # Vector DB education
```

---

## ✅ Success!

If you can:
- Upload a document
- See it process to "Ready" status
- Go to Search page
- Enter a query and get results with scores
- See color-coded similarity bars

**Congratulations! Stage 4 is working perfectly!** 🎉

You now have a fully functional semantic search system powered by ChromaDB vector storage.

---

## 🎯 Next Steps

- Experiment with different queries
- Upload more documents
- Read `LEARNING_NOTES.md` for vector DB concepts
- Try the `/api/search/experiment` endpoint
- Prepare for Stage 6: RAG (coming soon!)

---

**Need Help?**
- Check `STAGE4_SUMMARY.md` for detailed implementation
- Review `docs/ARCHITECTURE.md` for system design
- Read `docs/LEARNING_NOTES.md` for concepts
- Check backend logs for errors
- Verify all dependencies installed
