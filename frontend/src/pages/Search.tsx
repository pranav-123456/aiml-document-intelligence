/**
 * Vector Search Page - Stage 4
 * 
 * Educational interface for exploring semantic search using ChromaDB.
 * Students can:
 * - Search documents by meaning (not just keywords)
 * - See similarity scores and understand what they mean
 * - Filter results by document
 * - Compare search results between queries
 */

import { useState, useEffect } from 'react';
import { semanticSearch, listDocuments, getSearchStats } from '../services/api';
import type { SearchResultItem, Document, SearchStatsResponse } from '../types/api';
import './Search.css';

export default function Search() {
  const [query, setQuery] = useState('');
  const [topK, setTopK] = useState(10);
  const [filterDocId, setFilterDocId] = useState<number | null>(null);
  const [results, setResults] = useState<SearchResultItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [searchTime, setSearchTime] = useState<number | null>(null);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [stats, setStats] = useState<SearchStatsResponse | null>(null);

  // Load documents and stats on mount
  useEffect(() => {
    loadDocuments();
    loadStats();
  }, []);

  const loadDocuments = async () => {
    try {
      const response = await listDocuments('ready');
      setDocuments(response.documents);
    } catch (err) {
      console.error('Failed to load documents:', err);
    }
  };

  const loadStats = async () => {
    try {
      const response = await getSearchStats();
      setStats(response);
    } catch (err) {
      console.error('Failed to load stats:', err);
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!query.trim()) {
      setError('Please enter a search query');
      return;
    }

    setLoading(true);
    setError(null);
    setResults([]);

    try {
      const response = await semanticSearch({
        query: query.trim(),
        top_k: topK,
        document_id: filterDocId || undefined,
      });

      setResults(response.results);
      setSearchTime(response.search_time_ms);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Search failed');
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score: number): string => {
    if (score >= 0.9) return '#10b981'; // green
    if (score >= 0.7) return '#3b82f6'; // blue
    if (score >= 0.5) return '#f59e0b'; // orange
    return '#6b7280'; // gray
  };

  const getScoreLabel = (score: number): string => {
    if (score >= 0.9) return 'Extremely Similar';
    if (score >= 0.7) return 'Highly Similar';
    if (score >= 0.5) return 'Somewhat Similar';
    if (score >= 0.3) return 'Weakly Similar';
    return 'Not Similar';
  };

  return (
    <div className="search-page">
      <div className="search-header">
        <h1>🔍 Semantic Search</h1>
        <p className="subtitle">
          Search documents by meaning, not just keywords. Powered by ChromaDB vector similarity.
        </p>
      </div>

      {/* Stats Card */}
      {stats && (
        <div className="stats-card">
          <div className="stat-item">
            <span className="stat-label">Indexed Chunks:</span>
            <span className="stat-value">{stats.collection_info.total_chunks}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Embedding Model:</span>
            <span className="stat-value">{stats.config.embedding_model.split('/').pop()}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Vector Dimension:</span>
            <span className="stat-value">{stats.config.embedding_dimension}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Status:</span>
            <span className={`stat-value ${stats.health.status === 'healthy' ? 'healthy' : 'unhealthy'}`}>
              {stats.health.status === 'healthy' ? '✓ Healthy' : '✗ Unhealthy'}
            </span>
          </div>
        </div>
      )}

      {/* Search Form */}
      <form className="search-form" onSubmit={handleSearch}>
        <div className="form-group">
          <label htmlFor="query">Search Query</label>
          <input
            type="text"
            id="query"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g., What is machine learning?"
            className="query-input"
            disabled={loading}
          />
          <p className="help-text">
            💡 Try asking questions or describing what you're looking for
          </p>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="topK">
              Results to Return (Top-K): {topK}
            </label>
            <input
              type="range"
              id="topK"
              min="1"
              max="50"
              value={topK}
              onChange={(e) => setTopK(Number(e.target.value))}
              className="slider"
              disabled={loading}
            />
            <p className="help-text">
              Higher values return more results but may include less relevant chunks
            </p>
          </div>

          <div className="form-group">
            <label htmlFor="filterDoc">Filter by Document</label>
            <select
              id="filterDoc"
              value={filterDocId || ''}
              onChange={(e) => setFilterDocId(e.target.value ? Number(e.target.value) : null)}
              className="select"
              disabled={loading}
            >
              <option value="">All Documents</option>
              {documents.map((doc) => (
                <option key={doc.id} value={doc.id}>
                  {doc.original_name}
                </option>
              ))}
            </select>
          </div>
        </div>

        <button type="submit" className="search-btn" disabled={loading || !query.trim()}>
          {loading ? '🔄 Searching...' : '🔍 Search'}
        </button>
      </form>

      {/* Error Message */}
      {error && (
        <div className="error-message">
          <strong>Error:</strong> {error}
        </div>
      )}

      {/* Results */}
      {!loading && results.length > 0 && (
        <div className="results-section">
          <div className="results-header">
            <h2>Search Results</h2>
            <div className="results-meta">
              <span>{results.length} results</span>
              {searchTime && <span>• {searchTime.toFixed(2)}ms</span>}
            </div>
          </div>

          <div className="results-list">
            {results.map((result, index) => (
              <div key={result.chunk_id} className="result-card">
                <div className="result-header">
                  <div className="result-rank">#{index + 1}</div>
                  <div className="result-meta">
                    <span className="doc-name">{result.document_name}</span>
                    {result.source_page && (
                      <span className="source-info">Page {result.source_page}</span>
                    )}
                    {result.source_section && (
                      <span className="source-info">{result.source_section}</span>
                    )}
                  </div>
                </div>

                <div className="result-score">
                  <div className="score-bar-container">
                    <div
                      className="score-bar"
                      style={{
                        width: `${result.score * 100}%`,
                        backgroundColor: getScoreColor(result.score),
                      }}
                    />
                  </div>
                  <div className="score-info">
                    <span
                      className="score-value"
                      style={{ color: getScoreColor(result.score) }}
                    >
                      {(result.score * 100).toFixed(1)}%
                    </span>
                    <span className="score-label">{getScoreLabel(result.score)}</span>
                  </div>
                </div>

                <div className="result-content">
                  <p>{result.content}</p>
                </div>

                <div className="result-footer">
                  <span className="chunk-info">Chunk {result.chunk_index + 1}</span>
                  <span className="chunk-id">ID: {result.chunk_id}</span>
                  <span
                    className="score-tooltip"
                    title={`Distance: ${result.distance.toFixed(4)} | Score represents cosine similarity (0-1)`}
                  >
                    ℹ️ Score Details
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Empty State */}
      {!loading && !error && results.length === 0 && query && (
        <div className="empty-state">
          <p>No results found for "{query}"</p>
          <p className="help-text">
            Try different keywords or check if documents are indexed
          </p>
        </div>
      )}

      {/* Learning Info */}
      <div className="learning-section">
        <h3>🎓 Understanding Semantic Search</h3>
        <div className="learning-grid">
          <div className="learning-card">
            <h4>How It Works</h4>
            <p>
              1. Your query is converted into a 384-dimensional vector<br />
              2. ChromaDB finds chunks with similar vectors<br />
              3. Results are ranked by cosine similarity
            </p>
          </div>
          <div className="learning-card">
            <h4>Similarity Scores</h4>
            <p>
              <strong style={{ color: '#10b981' }}>90-100%:</strong> Extremely similar<br />
              <strong style={{ color: '#3b82f6' }}>70-90%:</strong> Highly similar<br />
              <strong style={{ color: '#f59e0b' }}>50-70%:</strong> Somewhat similar<br />
              <strong style={{ color: '#6b7280' }}>&lt;50%:</strong> Weakly similar
            </p>
          </div>
          <div className="learning-card">
            <h4>Try Experimenting</h4>
            <p>
              • Search with different wordings<br />
              • Compare specific vs general queries<br />
              • See how filtering affects results
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
