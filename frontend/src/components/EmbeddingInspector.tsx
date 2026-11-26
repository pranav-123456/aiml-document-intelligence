import { useState } from 'react';
import { inspectText } from '../services/api';
import { InspectResponse } from '../types/api';
import './EmbeddingInspector.css';

function EmbeddingInspector() {
  const [text, setText] = useState('');
  const [result, setResult] = useState<InspectResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleInspect = async () => {
    if (!text.trim()) {
      setError('Please enter some text');
      return;
    }

    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await inspectText({ text: text.trim() });
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to inspect text');
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && e.ctrlKey) {
      handleInspect();
    }
  };

  return (
    <div className="embedding-inspector">
      <h2 className="section-title">🔍 Text Embedding Inspector</h2>
      
      <div className="inspector-card">
        <div className="input-section">
          <label className="input-label">Enter text to generate its embedding:</label>
          <textarea
            className="text-input"
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Enter any text... (e.g., 'Neural networks learn from data')"
            rows={4}
          />
          <button
            className="btn-inspect"
            onClick={handleInspect}
            disabled={isLoading || !text.trim()}
          >
            {isLoading ? '⏳ Generating...' : '✨ Generate Embedding'}
          </button>
          <p className="hint">Tip: Press Ctrl+Enter to generate</p>
        </div>

        {error && (
          <div className="error-message">
            <span className="error-icon">❌</span>
            {error}
          </div>
        )}

        {result && (
          <div className="result-section">
            <div className="result-header">
              <h3>📊 Embedding Results</h3>
            </div>

            <div className="stats-grid">
              <div className="stat-item">
                <span className="stat-label">Dimension:</span>
                <span className="stat-value">{result.statistics.dimension}</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Text Length:</span>
                <span className="stat-value">{result.statistics.text_length} chars</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Vector Norm:</span>
                <span className="stat-value">{result.statistics.vector_norm.toFixed(4)}</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Min Value:</span>
                <span className="stat-value">{result.statistics.min_value.toFixed(4)}</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Max Value:</span>
                <span className="stat-value">{result.statistics.max_value.toFixed(4)}</span>
              </div>
              <div className="stat-item">
                <span className="stat-label">Mean:</span>
                <span className="stat-value">{result.statistics.mean_value.toFixed(4)}</span>
              </div>
            </div>

            <div className="embedding-preview">
              <h4>Vector Preview (first 10 dimensions):</h4>
              <div className="vector-display">
                {result.embedding_preview.map((value, idx) => (
                  <span key={idx} className="vector-value">
                    {value.toFixed(4)}
                  </span>
                ))}
                <span className="vector-ellipsis">...</span>
              </div>
            </div>

            <div className="explanation-box">
              <h4>💡 Understanding Embeddings</h4>
              <div className="explanation-item">
                <strong>What is this?</strong>
                <p>{result.explanation.what_is_this}</p>
              </div>
              <div className="explanation-item">
                <strong>Dimension:</strong>
                <p>{result.explanation.dimension}</p>
              </div>
              <div className="explanation-item">
                <strong>Normalized:</strong>
                <p>{result.explanation.normalized}</p>
              </div>
              <div className="explanation-item">
                <strong>Values Range:</strong>
                <p>{result.explanation.values_range}</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default EmbeddingInspector;
