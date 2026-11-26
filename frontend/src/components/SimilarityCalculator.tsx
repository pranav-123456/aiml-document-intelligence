import { useState } from 'react';
import { calculateSimilarity } from '../services/api';
import { SimilarityResponse } from '../types/api';
import './SimilarityCalculator.css';

function SimilarityCalculator() {
  const [text1, setText1] = useState('');
  const [text2, setText2] = useState('');
  const [result, setResult] = useState<SimilarityResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCalculate = async () => {
    if (!text1.trim() || !text2.trim()) {
      setError('Please enter both texts');
      return;
    }

    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await calculateSimilarity({
        text1: text1.trim(),
        text2: text2.trim(),
      });
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to calculate similarity');
    } finally {
      setIsLoading(false);
    }
  };

  const getSimilarityColor = (score: number) => {
    if (score > 0.7) return '#51cf66'; // Green
    if (score > 0.5) return '#ffc107'; // Yellow
    if (score > 0.3) return '#ff9800'; // Orange
    return '#ff6b6b'; // Red
  };

  const getSimilarityBar = (score: number) => {
    const percentage = ((score + 1) / 2) * 100; // Convert -1 to 1 range to 0-100%
    return percentage;
  };

  return (
    <div className="similarity-calculator">
      <h2 className="section-title">⚖️ Similarity Calculator</h2>
      
      <div className="calculator-card">
        <div className="input-section">
          <div className="input-group">
            <label className="input-label">Text 1:</label>
            <textarea
              className="text-input"
              value={text1}
              onChange={(e) => setText1(e.target.value)}
              placeholder="e.g., 'Neural networks are machine learning models'"
              rows={3}
            />
          </div>

          <div className="input-group">
            <label className="input-label">Text 2:</label>
            <textarea
              className="text-input"
              value={text2}
              onChange={(e) => setText2(e.target.value)}
              placeholder="e.g., 'Deep learning algorithms learn from data'"
              rows={3}
            />
          </div>

          <button
            className="btn-calculate"
            onClick={handleCalculate}
            disabled={isLoading || !text1.trim() || !text2.trim()}
          >
            {isLoading ? '⏳ Calculating...' : '📊 Calculate Similarity'}
          </button>
        </div>

        {error && (
          <div className="error-message">
            <span className="error-icon">❌</span>
            {error}
          </div>
        )}

        {result && (
          <div className="result-section">
            <div className="similarity-score-container">
              <div className="similarity-score">
                <div
                  className="score-value"
                  style={{ color: getSimilarityColor(result.similarity) }}
                >
                  {result.similarity.toFixed(4)}
                </div>
                <div className="score-label">Cosine Similarity</div>
              </div>

              <div className="similarity-bar-container">
                <div className="similarity-bar-labels">
                  <span>-1.0 (Opposite)</span>
                  <span>0.0 (Unrelated)</span>
                  <span>1.0 (Identical)</span>
                </div>
                <div className="similarity-bar-track">
                  <div
                    className="similarity-bar-fill"
                    style={{
                      width: `${getSimilarityBar(result.similarity)}%`,
                      backgroundColor: getSimilarityColor(result.similarity),
                    }}
                  />
                  <div
                    className="similarity-marker"
                    style={{
                      left: `${getSimilarityBar(result.similarity)}%`,
                    }}
                  />
                </div>
              </div>

              <div className="interpretation-box">
                <h4>🎯 Interpretation:</h4>
                <p>{result.interpretation}</p>
              </div>
            </div>

            <div className="explanation-section">
              <h4>💡 Understanding Similarity</h4>
              <div className="explanation-grid">
                <div className="explanation-item">
                  <strong>What is similarity?</strong>
                  <p>{result.explanation.what_is_similarity}</p>
                </div>
                <div className="explanation-item">
                  <strong>Range:</strong>
                  <p>{result.explanation.range}</p>
                </div>
                <div className="explanation-item">
                  <strong>Search Use:</strong>
                  <p>{result.explanation.search_use}</p>
                </div>
              </div>
            </div>

            <div className="embedding-previews">
              <h4>🔢 Embedding Previews (first 10 dimensions):</h4>
              <div className="preview-row">
                <div className="preview-label">Text 1:</div>
                <div className="vector-preview">
                  {result.embeddings.text1_embedding_preview.map((val, idx) => (
                    <span key={idx} className="preview-value">
                      {val.toFixed(3)}
                    </span>
                  ))}
                </div>
              </div>
              <div className="preview-row">
                <div className="preview-label">Text 2:</div>
                <div className="vector-preview">
                  {result.embeddings.text2_embedding_preview.map((val, idx) => (
                    <span key={idx} className="preview-value">
                      {val.toFixed(3)}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default SimilarityCalculator;
