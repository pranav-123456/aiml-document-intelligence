# ResearchMate AI - Project Rules

## Project Purpose

ResearchMate AI is an **AI/ML learning application** designed to demonstrate and teach core concepts in modern AI document processing pipelines. Users will upload research documents, and the system will:

- Extract and process text from documents
- Create embeddings using ML models
- Enable semantic search through vector similarity
- Answer questions using Retrieval-Augmented Generation (RAG)
- Provide citations and source tracking
- Generate summaries and quizzes

**Educational Priority**: The implementation must make the AI pipeline transparent, understandable, and testable. This is NOT a simple frontend that proxies every request to an external API. The goal is to learn how document processing, embeddings, retrieval, and RAG work under the hood.

## Development Rules

### Workspace Inspection
- **Always inspect the actual workspace before editing files**
- Never assume AGENTS.md, README.md, sample files, source code, folders, databases, or environment files already exist
- Check what's present before making changes

### Implementation Principles
- Preserve working features when adding new functionality
- Implement only the requested stage or feature
- Do not add unrelated improvements or refactors unless explicitly requested
- Explain important AI/ML code: algorithms, inputs, outputs, trade-offs

### Python Environment
- **Default to Python 3.11**; use Python 3.12 only if 3.11 is unavailable
- **Never use Python 3.13** for this project (compatibility issues with some ML libraries)
- Create the backend virtual environment with: `py -3.11 -m venv .venv` (or `py -3.12` if needed)
- Activate on Windows CMD: `.venv\Scripts\activate.bat`
- **Always verify** `python --version` after activation and before installing packages
- Use `python -m pip` only inside the activated environment

### Platform-Specific Commands
- Use **Windows CMD commands only** in user-facing instructions and documentation
- Example: Use `dir` not `ls`, `type` not `cat`, `&` not `&&` for command chaining

### Security
- Never expose or commit API keys or secrets
- Use environment variables for sensitive data
- Add `.env` to `.gitignore`

### Safety and Approval
- Never push to GitHub, deploy, delete project data, force-push, or run destructive database commands without explicit user approval
- This is a supervised learning project - ask before destructive operations

### Testing
- Do not claim tests passed unless they were actually run
- Show test output when reporting test results
- Run tests when implementing new features

## AI/ML Learning Goals

Throughout this project, focus on understanding:

1. **Document Processing**: Text extraction, chunking strategies, metadata preservation
2. **Embeddings**: How text becomes vectors, model selection, dimension trade-offs
3. **Vector Search**: Cosine similarity, semantic search vs keyword search
4. **Retrieval Systems**: BM25, vector search, hybrid approaches
5. **RAG (Retrieval-Augmented Generation)**: Context selection, prompt engineering, citation tracking
6. **Evaluation**: Measuring retrieval quality, answer accuracy, citation correctness

Code should be commented to explain WHY decisions are made, not just WHAT the code does.
