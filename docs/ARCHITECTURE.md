# ResearchMate AI - Architecture

## Implementation Status

### ✅ Stage 1: IMPLEMENTED
- Backend: FastAPI application with health endpoints
- Frontend: React + TypeScript + Vite with responsive layout
- Database: SQLite setup with SQLAlchemy
- Configuration: Environment-based settings

### ✅ Stage 3: IMPLEMENTED
- Text embedding generation using sentence-transformers
- 384-dimensional vectors stored in SQLite
- Inspection endpoints for learning

### ✅ Stage 4: IMPLEMENTED
- ChromaDB vector database integration
- Semantic search with cosine similarity
- Document filtering and top-k retrieval
- Frontend search interface

### 🚧 Stages 5-8: PLANNED (Not Yet Implemented)
- Advanced retrieval, RAG, summaries, quizzes, evaluation

---

## High-Level System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (React)                         │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Document   │  │    Search    │  │   Question   │          │
│  │    Upload    │  │  Interface   │  │   Answering  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  Citations   │  │  Summaries   │  │    Quizzes   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└───────────────────────────────┬─────────────────────────────────┘
                                │ REST API
                                │
┌───────────────────────────────▼─────────────────────────────────┐
│                      Backend (Python/Flask)                      │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                   API Layer (Flask/FastAPI)                 │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │   Document       │  │   Chunking       │  │   Embedding   │ │
│  │   Processing     │  │   Module         │  │   Generator   │ │
│  │                  │  │                  │  │               │ │
│  │ - PDF Extract    │  │ - Fixed Size     │  │ - Local Model │ │
│  │ - Text Extract   │  │ - Sentence-based │  │ - API (OpenAI)│ │
│  │ - Metadata       │  │ - Semantic       │  │               │ │
│  └──────────────────┘  └──────────────────┘  └───────────────┘ │
│                                                                   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │   Search &       │  │   RAG            │  │   Generation  │ │
│  │   Retrieval      │  │   Pipeline       │  │   (LLM)       │ │
│  │                  │  │                  │  │               │ │
│  │ - Vector Search  │  │ - Context Select │  │ - Answers     │ │
│  │ - BM25 Search    │  │ - Prompt Build   │  │ - Summaries   │ │
│  │ - Hybrid Search  │  │ - Citation Track │  │ - Quizzes     │ │
│  └──────────────────┘  └──────────────────┘  └───────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                   Evaluation Module                         │ │
│  │  - Retrieval Metrics  - Answer Accuracy  - Citation Check  │ │
│  └────────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────────┘
                                │
                                │
            ┌───────────────────┴───────────────────┐
            │                                       │
            ▼                                       ▼
┌───────────────────────┐             ┌───────────────────────┐
│   Vector Database     │             │   Document Storage    │
│                       │             │                       │
│ - ChromaDB / FAISS    │             │ - Metadata DB         │
│ - Embeddings          │             │ - Original Files      │
│ - Chunk Vectors       │             │ - Extracted Text      │
└───────────────────────┘             └───────────────────────┘
```

## Component Details

### Frontend (React + TypeScript)
- **Document Upload**: File upload interface with progress tracking
- **Document Management**: View, search, and delete uploaded documents
- **Search**: Semantic and keyword search interface
- **Question Answering**: Ask questions and view answers with citations
- **Citations**: Click to view source passages that support answers
- **Summaries**: View AI-generated document summaries
- **Quizzes**: Take automatically generated quizzes

### Backend API Layer
- **REST API**: Endpoints for all operations
- **Authentication**: User management (future enhancement)
- **Request Handling**: Coordinate between processing modules

### Document Processing
- **Text Extraction**: Extract text from PDFs and text files
- **Structure Preservation**: Track pages, sections, headings
- **Metadata Management**: Store document info, upload time, processing status

### Chunking Module
- **Fixed-Size Chunking**: Split text into fixed-size chunks with overlap
- **Sentence-Based**: Chunk on sentence boundaries
- **Semantic Chunking**: Group related sentences (advanced)
- **Metadata Tracking**: Link each chunk to source location

### Embedding Generator
- **Local Models**: sentence-transformers (e.g., all-MiniLM-L6-v2)
- **API Models**: OpenAI embeddings (optional)
- **Batch Processing**: Efficient embedding generation
- **Dimension Awareness**: Understand embedding size trade-offs

### Search & Retrieval
- **Vector Search**: Cosine similarity search in vector space
- **BM25 Search**: Traditional keyword-based search
- **Hybrid Search**: Combine vector and keyword scores
- **Top-K Results**: Return most relevant chunks

### RAG Pipeline
- **Context Selection**: Choose relevant chunks for question
- **Prompt Construction**: Build effective prompts with context
- **LLM Integration**: Query OpenAI, Anthropic, or local models
- **Citation Tracking**: Map answers back to source chunks
- **Confidence Scoring**: Assess answer quality

### Generation (LLM)
- **Question Answering**: Generate answers from retrieved context
- **Summarization**: Create document summaries
- **Quiz Generation**: Generate multiple-choice or open-ended questions
- **Prompt Engineering**: Optimize prompts for each task

### Evaluation Module
- **Retrieval Metrics**: Precision, Recall, Mean Reciprocal Rank (MRR)
- **Answer Accuracy**: Compare with expected answers
- **Citation Correctness**: Verify citations match ground truth
- **Test Suite**: Run evaluation on sample questions

### Storage
- **Vector Database**: Store and search embeddings (ChromaDB, FAISS, or Qdrant)
- **Document Storage**: Original files and extracted text
- **Metadata Database**: Document and chunk metadata (SQLite or PostgreSQL)

## Data Flow

### Document Upload Flow
1. User uploads PDF through frontend
2. Backend extracts text and structure
3. Text is chunked with metadata
4. Embeddings are generated for each chunk
5. Vectors stored in vector database
6. Metadata stored in document database

### Question Answering Flow
1. User asks question through frontend
2. Question is embedded using same model
3. Vector search finds top-k relevant chunks
4. Optional: BM25 search for keyword matching
5. Retrieved chunks are ranked and filtered
6. Context is built from top chunks
7. LLM generates answer with citations
8. Answer and source chunks returned to frontend

## Technology Choices (Planned)

### Why sentence-transformers?
- Local execution, no API costs
- Good performance for semantic search
- Educational: see embeddings generated locally

### Why ChromaDB or FAISS?
- ChromaDB: Easy to use, persistent storage, good for learning
- FAISS: Fast, efficient, industry-standard

### Why BM25 + Vector Search?
- Learn trade-offs between keyword and semantic approaches
- Hybrid search often outperforms either alone

### Why OpenAI API for LLM?
- Easier to get started than local models
- Good quality for RAG tasks
- Optional: Can add local models (Ollama) later

## Security Considerations

- API keys stored in environment variables
- File upload validation and size limits
- No direct file system access from frontend
- Input sanitization for all user queries

## Scalability Notes

This is a learning project, not production-ready:
- Single-threaded processing acceptable
- In-memory vector search acceptable for small datasets
- Local file storage acceptable
- Future: Could add job queues, distributed vector search, cloud storage


---

## Stage 4: Vector Storage & Semantic Search Architecture

### Data Architecture

**Separation of Concerns:**
- **SQLite**: Source of truth for all structured data
  - Documents table: metadata, status, full text
  - Chunks table: content, metadata, relationships, embeddings (JSON)
  - Handles: transactions, relationships, complex queries
  
- **ChromaDB**: Optimized vector search index
  - Collection: `researchmate_chunks`
  - Stores: 384-dim vectors, chunk text, minimal metadata
  - Handles: fast similarity search, filtering

**Why This Separation?**
1. Each system does what it's best at
2. Can rebuild ChromaDB from SQLite if needed
3. SQLite provides data durability and consistency
4. ChromaDB provides search performance

### ChromaDB Collection Schema

```python
Collection: "researchmate_chunks"
├─ IDs: "chunk_{id}" (e.g., "chunk_42")
├─ Embeddings: [384 floats] (normalized vectors)
├─ Documents: Full chunk text
└─ Metadata:
   ├─ chunk_id: int (SQLite primary key)
   ├─ document_id: int (for filtering)
   ├─ chunk_index: int (position in document)
   ├─ filename: str (original document name)
   ├─ source_page: str (optional)
   ├─ source_section: str (optional)
   └─ embedding_model: str (model identifier)
```

### Search Flow

```
User Query
    ↓
1. Encode Query → [384-dim vector]
    ↓
2. ChromaDB.query(
     query_embedding,
     top_k=10,
     where={"document_id": 5}  # optional filter
   )
    ↓
3. Returns: [(chunk_id, distance, text, metadata), ...]
    ↓
4. Convert distance → similarity score
    ↓
5. Enrich with SQLite metadata (document names)
    ↓
6. Return to frontend
```

### Similarity Scoring

**ChromaDB Distance → Similarity Conversion:**
- ChromaDB returns cosine distance (lower = more similar)
- Converted to similarity score: `similarity = 1 - distance`
- Score range: 0.0 (unrelated) to 1.0 (identical)

**Interpretation:**
- 0.9-1.0: Extremely similar (near-identical meaning)
- 0.7-0.9: Highly similar (related concepts)
- 0.5-0.7: Somewhat similar (loosely related)
- 0.3-0.5: Weakly similar (may share keywords)
- 0.0-0.3: Not similar (unrelated)

### API Endpoints

**POST /api/search/semantic**
- Semantic search with optional document filtering
- Returns: ranked results with scores and metadata
- Request: `{query, top_k, document_id?}`
- Response: `{query, results[], total_results, search_time_ms}`

**GET /api/search/stats**
- Vector store health and statistics
- Returns: collection info, chunk count, model info

**POST /api/search/experiment**
- Compare two queries side-by-side
- Shows query similarity and result overlap
- Educational tool for understanding semantic search

### Integration Points

**Document Upload:**
```python
# After storing chunks in SQLite
for chunk in chunks:
    vector_store.add_chunks([ChunkData(...)])
```

**Document Deletion:**
```python
# Delete from both stores
vector_store.delete_by_document_id(doc_id)
db.delete(document)  # Cascades to chunks
```

**Search:**
```python
# Encode query
embedding = embedding_service.encode_query(query)

# Search ChromaDB
results = vector_store.search(embedding, top_k=10)

# Enrich with SQLite metadata
# Return to user
```

### Error Handling

**Graceful Degradation:**
- If ChromaDB fails during upload → log error, continue
- If ChromaDB unavailable → return error to search API
- ChromaDB can be rebuilt from SQLite at any time

**Data Consistency:**
- SQLite is source of truth
- ChromaDB delete failures logged but don't block document deletion
- Backfill script can resync ChromaDB from SQLite

### Performance Characteristics

**Search Latency:**
- Embedding generation: ~10-50ms (depends on query length)
- ChromaDB search: ~5-20ms (small collections)
- Metadata enrichment: ~1-5ms (cached queries)
- Total: ~20-100ms for typical searches

**Indexing:**
- Document upload: +~50-200ms for ChromaDB insertion
- Scales linearly with chunk count
- Batch operations more efficient

### Frontend Features

**Search Page Components:**
1. **Query Input**: Free-form text search
2. **Top-K Slider**: Control result count (1-50)
3. **Document Filter**: Dropdown to filter by document
4. **Results Display**:
   - Similarity score visualization (color-coded bar)
   - Source document and page information
   - Chunk content with context
   - Ranking and relevance indicators

**Educational Elements:**
- Score interpretation guide
- Real-time search statistics
- Learning cards explaining semantic search
- Tooltips for technical terms

### Future Enhancements

**Stage 5 will add:**
- Hybrid search (combine vector + BM25)
- Re-ranking strategies
- Multi-query retrieval
- Query expansion

**Production Considerations:**
- Use pgvector for PostgreSQL-based deployments
- Add caching layer for frequent queries
- Implement query rate limiting
- Add search analytics and logging
