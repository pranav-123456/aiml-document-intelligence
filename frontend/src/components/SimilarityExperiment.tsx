import { useState } from 'react';
import { runExperiment } from '../services/api';
import { ExperimentResponse } from '../types/api';
import './SimilarityExperiment.css';

function SimilarityExperiment() {
  const [relatedText1, setRelatedText1] = useState('');
  const [relatedText2, setRelatedText2] = useState('');
  const [unrelatedText, setUnrelatedText] = useState('');
  const [result, setResult] = useState<ExperimentResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadExample = () => {
    setRelatedText1('Neural networks learn from data using backpropagation');
    setRelatedText2('Machine learning models are trained on datasets');
    setUnrelatedText('The recipe for chocolate chip cookies requires butter and sugar');
  };

  const handleRunExperiment = async () => {
    if (!relatedText1.trim() || !relatedText2.trim() || !unrelatedText.trim()) {
      setError('Please enter all three texts');
      return;
    }

    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await runExperiment({
        related_text1: relatedText1.trim(),
        related_text2: relatedText2.trim(),
        unrelated_text: unrelatedText.trim(),
      });
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to run experiment');
    } finally {
      setIsLoading(false);
    }
  };

  const getSimilarityColor = (score: number) => {
    if (score > 0.7) return '#51cf66';
    if (score > 0.5) return '#ffc107';
    if (score > 0.3) return '#ff9800';
    return '#ff6b6b';
  };

  return (
    <div className="similarity-experiment">
      <h2 className="section-title">🧪 Similarity Experiment</h2>
      
      <div className="experiment-card">
        <div className="experiment-intro">
          <p>
            This experiment demonstrates how semantic similarity works. Enter three texts:
            two that are related and one that is unrelated. The system will show you how
            similar texts cluster together in the embedding space.
          </p>
          <button className="btn-example" onClick={loadExample}>
            📝 Load Example
          </button>
        </div>

        <div className="input-section">
          <div className="input-group">
            <label className="input-label">
              Related Text 1: <span className="label-hint">(semantically similar to text 2)</span>
            </label>
            <textarea
              className="text-input"
              value={relatedText1}
              onChange={(e) => setRelatedText1(e.target.value)}
              placeholder="e.g., 'Neural networks learn from data'"
              rows={2}
            />
          </div>

          <div className="input-group">
            <label className="input-label">
              Related Text 2: <span className="label-hint">(semantically similar to text 1)</span>
            </label>
            <textarea
              className="text-input"
              value={relatedText2}
              onChange={(e) => setRelatedText2(e.target.value)}
              placeholder="e.g., 'Machine learning models are trained on datasets'"
              rows={2}
            />
          </div>

          <div className="input-group">
            <label className="input-label">
              Unrelated Text: <span className="label-hint">(different topic)</span>
            </label>
            <textarea
              className="text-input"
              value={unrelatedText}
              onChange={(e) => setUnrelatedText(e.target.value)}
              placeholder="e.g., 'Recipe for chocolate chip cookies'"
              rows={2}
            />
          </div>

          <button
            className="btn-experiment"
            onClick={handleRunExperiment}
            disabled={isLoading || !relatedText1.trim() || !relatedText2.trim() || !unrelatedText.trim()}
          >
            {isLoading ? '⏳ Running Experiment...' : '🚀 Run Experiment'}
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
            <h3>📊 Experiment Results</h3>

            <div className="similarity-matrix">
              <div className="matrix-row">
                <div className="matrix-cell header-cell">Comparison</div>
                <div className="matrix-cell header-cell">Similarity Score</div>
                <div className="matrix-cell header-cell">Expected</div>
              </div>

              <div className="matrix-row">
                <div className="matrix-cell label-cell">Related 1 ↔ Related 2</div>
                <div className="matrix-cell score-cell">
                  <span
                    className="score-badge"
                    style={{
                      backgroundColor: getSimilarityColor(result.similarities.related_1_vs_related_2.score),
                    }}
                  >
                    {result.similarities.related_1_vs_related_2.score.toFixed(4)}
                  </span>
                </div>
                <div className="matrix-cell expected-cell">
                  {result.similarities.related_1_vs_related_2.expected}
                </div>
              </div>

              <div className="matrix-row">
                <div className="matrix-cell label-cell">Related 1 ↔ Unrelated</div>
                <div className="matrix-cell score-cell">
                  <span
                    className="score-badge"
                    style={{
                      backgroundColor: getSimilarityColor(result.similarities.related_1_vs_unrelated.score),
                    }}
                  >
                    {result.similarities.related_1_vs_unrelated.score.toFixed(4)}
                  </span>
                </div>
                <div className="matrix-cell expected-cell">
                  {result.similarities.related_1_vs_unrelated.expected}
                </div>
              </div>

              <div className="matrix-row">
                <div className="matrix-cell label-cell">Related 2 ↔ Unrelated</div>
                <div className="matrix-cell score-cell">
                  <span
                    className="score-badge"
                    style={{
                      backgroundColor: getSimilarityColor(result.similarities.related_2_vs_unrelated.score),
                    }}
                  >
                    {result.similarities.related_2_vs_unrelated.score.toFixed(4)}
                  </span>
                </div>
                <div className="matrix-cell expected-cell">
                  {result.similarities.related_2_vs_unrelated.expected}
                </div>
              </div>
            </div>

            <div className="analysis-box">
              <h4>📈 Analysis</h4>
              <div className="analysis-stats">
                <div className="stat-row">
                  <span className="stat-label">Related pair similarity:</span>
                  <span className="stat-value" style={{ color: getSimilarityColor(result.analysis.related_pair_similarity) }}>
                    {result.analysis.related_pair_similarity.toFixed(4)}
                  </span>
                </div>
                <div className="stat-row">
                  <span className="stat-label">Unrelated avg similarity:</span>
                  <span className="stat-value" style={{ color: getSimilarityColor(result.analysis.related_vs_unrelated_avg) }}>
                    {result.analysis.related_vs_unrelated_avg.toFixed(4)}
                  </span>
                </div>
                {typeof result.analysis.ratio === 'number' && (
                  <div className="stat-row">
                    <span className="stat-label">Ratio (related/unrelated):</span>
                    <span className="stat-value">{result.analysis.ratio.toFixed(2)}x</span>
                  </div>
                )}
              </div>
              <div className="conclusion">
                <strong>Conclusion:</strong> {result.analysis.conclusion}
              </div>
            </div>

            <div className="learning-box">
              <h4>💡 {result.learning_note.key_insight}</h4>
              <div className="learning-item">
                <strong>How it works:</strong>
                <p>{result.learning_note.explanation}</p>
              </div>
              <div className="learning-item">
                <strong>Why it works:</strong>
                <p>{result.learning_note.why_it_works}</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default SimilarityExperiment;
