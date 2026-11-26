---
trigger: always_on
---

# ResearchMate AI - Workspace Rules

## Project Focus
AI/ML learning application demonstrating document processing, embeddings, vector search, and RAG. Implementation must be transparent and educational, not just API calls.

## Python Environment
- **Default: Python 3.11** (3.12 acceptable fallback)
- **Never use Python 3.13** (ML library compatibility issues)
- Create venv: `py -3.11 -m venv .venv` or `py -3.12 -m venv .venv`
- Activate: `.venv\Scripts\activate.bat`
- Verify version after activation: `python --version`
- Install packages: `python -m pip install <package>`

## Commands
- Use Windows CMD syntax only in user-facing instructions
- Examples: `dir`, `type`, `&` for chaining

## Development
- Inspect workspace before editing - never assume files exist
- Preserve working features when adding new functionality
- Implement only the requested stage
- Explain AI/ML algorithms, inputs, outputs, trade-offs

## Testing
- Do not claim tests passed unless actually run
- Show test output when reporting results

## Security & Safety
- Never expose or commit API keys
- Never push, deploy, delete data, force-push, or run destructive DB commands without explicit approval
