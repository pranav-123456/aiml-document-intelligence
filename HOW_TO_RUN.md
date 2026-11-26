# How to Run ResearchMate AI - Stage 4

## 🎯 Complete Running Instructions

This guide will get ResearchMate AI running with full Stage 4 semantic search capabilities.

---

## ⚡ Quick Start (Recommended)

### 1. Run Automatic Setup

Double-click `SETUP_AND_RUN.bat` or run from command prompt:

```cmd
SETUP_AND_RUN.bat
```

This will:
- ✅ Check Python 3.11/3.12
- ✅ Create virtual environment
- ✅ Install all dependencies (including chromadb)
- ✅ Run tests to verify installation
- ✅ Setup frontend
- ✅ Report success

**Expected time:** 2-5 minutes (first run)

### 2. Start Backend

Double-click `START_BACKEND.bat` or run:

```cmd
START_BACKEND.bat
```

**Wait for:**
```
✅ Python 3.11.x detected (supported)
✅ Database initialized
INFO: Uvicorn running on http://0.0.0.0:8000
```

✅ **Backend ready at:** http://localhost:8000

### 3. Start Frontend (New Terminal)

Double-click `START_FRONTEND.bat` or run:

```cmd
START_FRONTEND.bat
```

**Wait for:**
```
VITE v4.x.x ready in xxx ms
➜ Local: http://localhost:5173/
```

✅ **Frontend ready at:** http://localhost:5173

### 4. Open Application

Open browser to: **http://localhost:5173**

You should see:
- 📖 Library
- 🔍 Explore
- 🔎 Search (NEW!)
- 🎓 Study

---

## 📝 Manual Setup (Alternative)

If automatic setup doesn't work, follow these manual steps:

### Backend Setup

```cmd
REM 1. Navigate to backend
cd backend

REM 2. Create virtual environment (Python 3.11 or 3.12)
py -3.11 -m venv .venv

REM 3. Activate virtual environment
.venv\Scripts\activate.bat

REM 4. Upgrade pip
python -m pip install --upgrade pip

REM 5. Install dependencies
python -m pip install -r requirements.txt

REM 6. Verify ChromaDB
python -c "import chromadb; print('ChromaDB OK:', chromadb.__version__)"

REM 7. Run tests (optional)
python -m pytest -v

REM 8. Start server
python main.py
```

### Frontend Setup

```cmd
REM 1. Navigate to frontend (new terminal)
cd frontend

REM 2. Install dependencies
npm install

REM 3. Start dev server
npm run dev
```

---

## 🧪 Verify Installation

### Run Tests

```cmd
RUN_TESTS.bat
```

Or manually:

```cmd
cd backend
.venv\Scripts\activate.bat
python -m pytest -v --tb=short
```

**Expected Results:**
```
======================== test session starts ========================
test_health.py::test_health_endpoint PASSED                    [ 1%]
test_health.py::test_health_simple_endpoint PASSED             [ 2%]
...
test_vector_store.py::test_add_chunks PASSED                   [XX%]
test_vector_store.py::test_search_basic PASSED                 [XX%]
...
test_search.py::test_semantic_search_endpoint PASSED           [XX%]
...
======================== 56 passed in X.XXs =========================
```

✅ **All 56 tests should pass**

---

## 🚀 Usage Guide

### Step 1: Upload Documents

1. Click **Library** in navigation
2. Click **Upload Document** button
3. Select TXT, PDF, or MD file
4. Wait for processing (status → Ready)
5. See document with chunk count

**Behind the scenes:**
- Text extracted
- Split into chunks (500 chars with 50 overlap)
- Each chunk embedded to 384-dim vector
- Stored in SQLite + indexed in ChromaDB

### Step 2: Search Documents

1. Click **Search** in navigation
2. See statistics dashboard:
   - Indexed Chunks: (count)
   - Model: all-MiniLM-L6-v2
   - Status: ✓ Healthy

3. Enter query:
   ```
   What is machine learning?
   explain neural networks
   how does training work?
   ```

4. Adjust top-k slider (1-50 results)
5. Optionally filter by document
6. Click **🔍 Search**

### Step 3: Understand Results

Results show:
- **Rank**: #1, #2, #3...
- **Score Bar**: Color-coded
  - 🟢 90-100%: Extremely similar
  - 🔵 70-90%: Highly similar
  - 🟡 50-70%: Somewhat similar
  - ⚪ <50%: Weakly similar
- **Source**: Document name, page, section
- **Content**: Full chunk text
- **Time**: Search time in ms

---

## 🎓 Try These Experiments

### Experiment 1: Query Variations

Upload a document about machine learning, then try:

```
Query 1: "machine learning algorithms"
Query 2: "ML methods"
Query 3: "how computers learn"
```

**Observe:** Similar results despite different wording!

### Experiment 2: Specific vs General

```
Specific: "backpropagation gradient descent"
General: "neural network training"
```

**Observe:** Specific gets higher scores on exact matches

### Experiment 3: Document Filtering

1. Upload 2 documents on different topics
2. Search without filter
3. Select one document from dropdown
4. Search again

**Observe:** Filtered results only from selected document

### Experiment 4: Top-K Impact

```
Try top_k = 5 (fewer results)
Try top_k = 20 (more results)
```

**Observe:** More results = lower minimum scores

---

## 📂 Directory Structure

After setup, you'll have:

```
ResearchMate AI/
├── backend/
│   ├── .venv/              ← Virtual environment
│   ├── chroma_data/        ← ChromaDB storage (created on first run)
│   ├── uploads/            ← Your uploaded documents
│   ├── researchmate.db     ← SQLite database
│   └── ...
├── frontend/
│   ├── node_modules/       ← NPM packages
│   ├── dist/               ← Built frontend
│   └── ...
└── ...
```

---

## 🔧 Configuration

### Backend Configuration

File: `backend/config.py`

```python
# ChromaDB settings (Stage 4)
chroma_persist_directory: str = "./chroma_data"
chroma_collection_name: str = "researchmate_chunks"

# Embedding settings
embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
embedding_dimension: int = 384
```

### Frontend Configuration

File: `frontend/vite.config.ts`

```typescript
server: {
  proxy: {
    '/api': 'http://localhost:8000'
  }
}
```

---

## 🌐 API Endpoints

### Available Endpoints

**Health:**
- `GET /api/health` - System health
- `GET /api/health/simple` - Quick health check

**Documents:**
- `POST /api/documents/upload` - Upload document
- `GET /api/documents` - List documents
- `GET /api/documents/{id}` - Document details
- `GET /api/documents/{id}/chunks` - Document chunks
- `DELETE /api/documents/{id}` - Delete document

**Embeddings:**
- `GET /api/embeddings/info` - Model info
- `POST /api/embeddings/inspect` - Inspect text embedding
- `POST /api/embeddings/similarity` - Calculate similarity
- `POST /api/embeddings/experiment` - Similarity experiment

**Search (Stage 4):** ⭐ NEW
- `POST /api/search/semantic` - Semantic search
- `GET /api/search/stats` - Vector store statistics
- `POST /api/search/experiment` - Compare two queries

### API Documentation

Interactive docs: http://localhost:8000/docs

---

## 🐛 Troubleshooting

### Backend Won't Start

**Problem:** `ModuleNotFoundError: No module named 'chromadb'`

**Solution:**
```cmd
cd backend
.venv\Scripts\activate.bat
python -m pip install chromadb==0.4.22
```

---

**Problem:** `Python 3.13 is not supported`

**Solution:**
```cmd
cd backend
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

---

**Problem:** `Address already in use: 8000`

**Solution:**
1. Close other instances
2. Or kill process:
   ```cmd
   netstat -ano | findstr :8000
   taskkill /PID <PID> /F
   ```

---

### Frontend Won't Start

**Problem:** `Cannot find module ...`

**Solution:**
```cmd
cd frontend
npm install
npm run dev
```

---

**Problem:** `Port 5173 already in use`

**Solution:**
1. Close other Vite instances
2. Or kill process

---

### No Search Results

**Problem:** Search returns 0 results

**Check:**
1. ✅ Documents uploaded? (Library page)
2. ✅ Status is "Ready"?
3. ✅ Search stats shows chunks > 0?
4. ✅ Try broader query terms

**Debug:**
```cmd
REM Check vector store stats
curl http://localhost:8000/api/search/stats

REM Check documents
curl http://localhost:8000/api/documents
```

---

### ChromaDB Issues

**Problem:** Permission error on `chroma_data`

**Solution:**
```cmd
cd backend
mkdir chroma_data
```

---

**Problem:** ChromaDB corrupted

**Solution:**
```cmd
REM Backup if needed
cd backend
rmdir /s chroma_data

REM Restart backend - will recreate
REM Re-upload documents to re-index
```

---

## 📊 Performance Expectations

### First Run
- Model download: ~90MB (one-time)
- Model loading: ~5-10 seconds
- First search: ~1-2 seconds

### Normal Operation
- Document upload: 1-5 seconds
- Search: 50-200ms
- Stats endpoint: <100ms

### Scaling
- Works well: up to 1000 documents
- Search speed: constant (vector index)
- Upload time: scales with document size

---

## ✅ Success Checklist

Your setup is working if you can:

- [ ] Run `SETUP_AND_RUN.bat` without errors
- [ ] Start backend with `START_BACKEND.bat`
- [ ] Start frontend with `START_FRONTEND.bat`
- [ ] Access http://localhost:5173
- [ ] See all 4 navigation links
- [ ] Upload a document (Library)
- [ ] See "Ready" status
- [ ] Go to Search page
- [ ] See statistics (indexed chunks > 0)
- [ ] Enter query and get results
- [ ] See color-coded scores
- [ ] Results are relevant to query
- [ ] Run tests - all pass

---

## 📚 Next Steps

1. **Upload diverse documents**
   - Try different file types (TXT, PDF, MD)
   - Upload academic papers
   - Try different domains

2. **Experiment with search**
   - Try the experiments above
   - Compare query variations
   - Test document filtering

3. **Read documentation**
   - `LEARNING_NOTES.md` - Concepts
   - `ARCHITECTURE.md` - Design
   - `STAGE4_SUMMARY.md` - Details

4. **Explore code**
   - `backend/services/vector_store.py`
   - `backend/routes/search.py`
   - `frontend/src/pages/Search.tsx`

5. **Prepare for Stage 6**
   - Stage 5 (advanced retrieval) is optional
   - Stage 6 will add RAG with LLMs
   - You'll use this search for context retrieval

---

## 🎯 Quick Reference Commands

```cmd
REM Setup everything
SETUP_AND_RUN.bat

REM Start backend
START_BACKEND.bat

REM Start frontend
START_FRONTEND.bat

REM Run tests
RUN_TESTS.bat

REM Manual backend
cd backend & .venv\Scripts\activate.bat & python main.py

REM Manual frontend
cd frontend & npm run dev

REM Check health
curl http://localhost:8000/api/health

REM Check search stats
curl http://localhost:8000/api/search/stats
```

---

## 🎉 You're Ready!

If everything is working, you now have:
- ✅ Full-stack application running
- ✅ Document upload and processing
- ✅ Text embeddings (384 dimensions)
- ✅ ChromaDB vector storage
- ✅ Semantic search with filtering
- ✅ Beautiful frontend with score visualization
- ✅ 56 passing tests

**Congratulations! Stage 4 is complete!** 🚀

---

**Need Help?**
- Check `STAGE4_QUICKSTART.md` for detailed guide
- Review `STAGE4_SUMMARY.md` for implementation
- Read `docs/LEARNING_NOTES.md` for concepts
- Check backend terminal for error messages
- Verify dependencies installed correctly
