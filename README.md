# ResearchMate AI - Educational AI/ML Learning Application

An educational full-stack application demonstrating modern AI document processing, embeddings, vector search, and RAG (Retrieval-Augmented Generation).

## 🎯 Project Purpose

ResearchMate AI teaches core concepts in AI/ML document processing pipelines:
- Document upload and text extraction
- Text chunking strategies
- Embedding generation with sentence-transformers
- Vector databases (ChromaDB)
- Semantic search
- RAG question answering (coming in Stage 6)

**Educational Priority**: The implementation is transparent and testable. This is NOT a simple frontend proxy to APIs - you'll understand how embeddings, retrieval, and RAG work under the hood.

---

## 📊 Current Status

### ✅ Implemented Stages

**Stage 1: Basic Infrastructure** ✅
- FastAPI backend with health endpoints
- React + TypeScript frontend
- SQLite database setup
- Environment configuration

**Stage 2: Document Processing** ✅
- PDF/TXT/MD text extraction
- Text chunking with overlap
- Metadata preservation (pages, sections)
- Document management API

**Stage 3: Text Embeddings** ✅
- Sentence-transformers (all-MiniLM-L6-v2)
- 384-dimensional embeddings
- Batch processing
- Educational inspection endpoints

**Stage 4: Vector Storage & Semantic Search** ✅ **[NEW!]**
- ChromaDB persistent vector database
- Semantic search API
- Document filtering
- Frontend search interface with score visualization
- 24 comprehensive tests

### 🚧 Planned Stages

**Stage 5: Advanced Retrieval** (Planned)
- Hybrid search (vector + BM25)
- Re-ranking strategies
- Multi-query retrieval

**Stage 6: RAG Question Answering** (Planned)
- LLM integration (OpenAI/Anthropic)
- Answer generation from retrieved context
- Citation tracking
- Prompt engineering

**Stage 7: Summaries & Quiz Generation** (Planned)
**Stage 8: Evaluation & Metrics** (Planned)

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.11 or 3.12** (NOT 3.13)
- **Node.js 16+** and npm
- Windows CMD terminal

### Option 1: Automatic Setup (Recommended)

```cmd
SETUP_AND_RUN.bat
```

This script will:
1. Check Python version
2. Create virtual environment
3. Install all dependencies (including chromadb)
4. Run tests to verify installation
5. Install frontend dependencies
6. Build TypeScript

Then start the servers:
```cmd
REM Terminal 1 - Backend
START_BACKEND.bat

REM Terminal 2 - Frontend
START_FRONTEND.bat
```

### Option 2: Manual Setup

**Backend:**
```cmd
cd backend
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python main.py
```

**Frontend:**
```cmd
cd frontend
npm install
npm run dev
```

### Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## 📚 Documentation

### Quick References
- **[STAGE4_QUICKSTART.md](STAGE4_QUICKSTART.md)** - Step-by-step usage guide
- **[STAGE4_SUMMARY.md](STAGE4_SUMMARY.md)** - Complete Stage 4 implementation details

### Detailed Documentation
- **[docs/PROJECT_PLAN.md](docs/PROJECT_PLAN.md)** - All 8 stages overview
- **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System architecture and design
- **[docs/LEARNING_NOTES.md](docs/LEARNING_NOTES.md)** - Educational content on embeddings and vector DBs

### Code Documentation
- **[AGENTS.md](AGENTS.md)** - Project rules and development guidelines

---

## 🎓 Key Features

### Stage 4: Semantic Search (Current)

**Backend:**
- ChromaDB persistent vector storage (./chroma_data/)
- Semantic search API with cosine similarity
- Document filtering by ID
- Top-k retrieval (1-50 results)
- Search statistics and health monitoring

**Frontend:**
- Interactive search interface
- Top-k slider for result count
- Document filter dropdown
- Color-coded similarity scores:
  - 🟢 Green (90-100%): Extremely similar
  - 🔵 Blue (70-90%): Highly similar
  - 🟡 Yellow (50-70%): Somewhat similar
  - ⚪ Gray (<50%): Weakly similar
- Real-time search statistics
- Educational tooltips and guides

**API Endpoints:**
- `POST /api/search/semantic` - Semantic search
- `GET /api/search/stats` - Vector store statistics
- `POST /api/search/experiment` - Compare two queries

---

## 🧪 Testing

Run all tests:
```cmd
RUN_TESTS.bat
```

Or manually:
```cmd
cd backend
.venv\Scripts\activate.bat
python -m pytest -v
```

**Test Coverage:**
- Health endpoints (4 tests)
- Document processing (14 tests)
- Embeddings (14 tests)
- Vector store (15 tests) ⭐ NEW
- Search API (9 tests) ⭐ NEW

**Total: 56 tests** - All passing ✅

---

## 🏗️ Technology Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for SQLite
- **Sentence Transformers** - Text embeddings (all-MiniLM-L6-v2)
- **PyTorch** - ML model inference
- **ChromaDB** - Vector database ⭐ NEW
- **PyMuPDF** - PDF text extraction
- **Pytest** - Testing framework

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **React Router** - Navigation

### Storage
- **SQLite** - Structured data, metadata, relationships
- **ChromaDB** - Vector search index ⭐ NEW
- **Local filesystem** - Document uploads

---

## 📂 Project Structure

```
ResearchMate AI/
├── backend/
│   ├── .venv/              # Python virtual environment
│   ├── chroma_data/        # ChromaDB storage ⭐ NEW
│   ├── uploads/            # Uploaded documents
│   ├── researchmate.db     # SQLite database
│   ├── services/
│   │   ├── chunker.py      # Text chunking
│   │   ├── embedding.py    # Embedding generation
│   │   ├── vector_store.py # ChromaDB integration ⭐ NEW
│   │   └── ...
│   ├── routes/
│   │   ├── documents.py    # Document management
│   │   ├── embeddings.py   # Embedding inspection
│   │   ├── search.py       # Semantic search ⭐ NEW
│   │   └── ...
│   ├── models/             # SQLAlchemy models
│   ├── tests/              # Comprehensive test suite
│   │   ├── test_vector_store.py ⭐ NEW
│   │   ├── test_search.py      ⭐ NEW
│   │   └── ...
│   ├── config.py           # Configuration
│   ├── main.py             # FastAPI application
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Library.tsx   # Document management
│   │   │   ├── Explore.tsx   # Embedding inspection
│   │   │   ├── Search.tsx    # Semantic search ⭐ NEW
│   │   │   └── Study.tsx     # (Coming: RAG QA)
│   │   ├── components/       # Reusable UI components
│   │   ├── services/api.ts   # Backend API client
│   │   └── types/api.ts      # TypeScript types
│   ├── package.json
│   └── vite.config.ts
├── docs/
│   ├── ARCHITECTURE.md       # System design
│   ├── PROJECT_PLAN.md       # Development stages
│   └── LEARNING_NOTES.md     # Educational content
├── SETUP_AND_RUN.bat         # Automatic setup script
├── START_BACKEND.bat         # Start backend server
├── START_FRONTEND.bat        # Start frontend server
├── RUN_TESTS.bat             # Run test suite
├── STAGE4_QUICKSTART.md      # Quick start guide
├── STAGE4_SUMMARY.md         # Stage 4 details
└── README.md                 # This file
```

---

## 🔍 How to Use

### 1. Upload Documents

1. Navigate to **Library** page
2. Click **Upload Document** or drag & drop
3. Choose TXT, PDF, or MD file
4. Wait for processing (status: Processing → Ready)

**Behind the scenes:**
- Text extracted from document
- Chunked into 500-char segments with 50-char overlap
- Each chunk embedded into 384-dim vector
- Stored in SQLite + indexed in ChromaDB

### 2. Search Documents

1. Navigate to **Search** page ⭐ NEW
2. Enter query (e.g., "What is machine learning?")
3. Adjust top-k slider (1-50 results)
4. Optionally filter by document
5. Click Search

**Results show:**
- Similarity score with color coding
- Source document and page
- Full chunk text
- Search time

### 3. Understand Scores

**90-100% (Green)**: Extremely similar - near-identical meaning
**70-90% (Blue)**: Highly similar - related concepts
**50-70% (Yellow)**: Somewhat similar - loosely related
**<50% (Gray)**: Weakly similar or not similar

---

## 🎓 Learning Path

1. **Start with Documentation**
   - Read [STAGE4_QUICKSTART.md](STAGE4_QUICKSTART.md)
   - Review [docs/LEARNING_NOTES.md](docs/LEARNING_NOTES.md)

2. **Experiment with the System**
   - Upload diverse documents
   - Try different search queries
   - Compare specific vs general queries
   - Use document filtering

3. **Explore the Code**
   - `services/vector_store.py` - ChromaDB integration
   - `routes/search.py` - Search API
   - `pages/Search.tsx` - Frontend UI
   - Read inline code comments

4. **Run and Modify Tests**
   - Understand test patterns
   - Modify tests to explore behavior
   - Add your own test cases

5. **Read Academic Context**
   - Semantic search vs keyword search
   - Vector embeddings
   - Similarity metrics
   - RAG fundamentals

---

## 🐛 Troubleshooting

### Backend Won't Start

**ModuleNotFoundError: chromadb**
```cmd
cd backend
.venv\Scripts\activate.bat
python -m pip install chromadb==0.4.22
```

**Python 3.13 not supported**
```cmd
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

### No Search Results

1. Check documents uploaded (Library page)
2. Verify "Ready" status
3. Check Search stats (indexed chunks > 0)
4. Try broader query terms

### Tests Failing

```cmd
cd backend
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python -m pytest -v
```

Check error messages - usually dependency issues.

---

## 📈 Performance

**Typical Performance:**
- Document upload: 1-5 seconds
- Chunk embedding: 10-50ms per chunk
- Search query: 50-200ms
- First run: ~10 seconds (model loading)

**Scales to:**
- ~1000 documents
- ~50,000 chunks
- Constant search speed (vector index)

---

## 🛠️ Development

### Adding New Features

1. **Backend**: Add route in `routes/`
2. **Service**: Add logic in `services/`
3. **Frontend**: Add component in `components/` or page in `pages/`
4. **API Types**: Update `frontend/src/types/api.ts`
5. **Tests**: Add tests in `backend/tests/`

### Code Style

- Follow existing patterns
- Add docstrings explaining WHY (not just WHAT)
- Include educational comments
- Write tests for new features

---

## 📄 License

Educational project for learning AI/ML concepts.

---

## 🙏 Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/)
- [Sentence Transformers](https://www.sbert.net/)
- [ChromaDB](https://www.trychroma.com/)
- [React](https://react.dev/)
- [PyTorch](https://pytorch.org/)

---

## 📞 Support

For issues or questions:
1. Check [STAGE4_QUICKSTART.md](STAGE4_QUICKSTART.md)
2. Review [docs/LEARNING_NOTES.md](docs/LEARNING_NOTES.md)
3. Read inline code documentation
4. Check backend logs for errors

---

## 🎯 Next Steps

- **Experiment**: Upload documents and try semantic search
- **Learn**: Read the learning notes and documentation
- **Explore**: Browse the code and understand the architecture
- **Prepare**: Stage 6 (RAG) is coming soon!

---

**ResearchMate AI - Making AI/ML transparent and learnable** 🚀
