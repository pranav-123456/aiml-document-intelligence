import { useState, useEffect } from 'react';
import { getEmbeddingInfo } from '../services/api';
import { EmbeddingInfoResponse } from '../types/api';
import './ModelInfo.css';

function ModelInfo() {
  const [info, setInfo] = useState<EmbeddingInfoResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadModelInfo();
  }, []);

  const loadModelInfo = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await getEmbeddingInfo();
      setInfo(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load model info');
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="model-info">
        <h2 className="section-title">🤖 Embedding Model</h2>
        <div className="loading-box">⏳ Loading model information...</div>
      </div>
    );
  }

  if (error || !info) {
    return (
      <div className="model-info">
        <h2 className="section-title">🤖 Embedding Model</h2>
        <div className="error-box">❌ {error || 'Failed to load model info'}</div>
      </div>
    );
  }

  const getStatusBadge = () => {
    switch (info.status) {
      case 'ready':
        return { emoji: '✅', text: 'Ready', className: 'status-ready' };
      case 'not_loaded':
        return { emoji: '⚠️', text: 'Not Loaded', className: 'status-warning' };
      case 'error':
        return { emoji: '❌', text: 'Error', className: 'status-error' };
      default:
        return { emoji: '❓', text: 'Unknown', className: 'status-unknown' };
    }
  };

  const statusBadge = getStatusBadge();

  return (
    <div className="model-info">
      <h2 className="section-title">🤖 Embedding Model</h2>
      
      <div className="info-card">
        <div className="status-row">
          <span className="status-label">Status:</span>
          <span className={`status-badge ${statusBadge.className}`}>
            {statusBadge.emoji} {statusBadge.text}
          </span>
        </div>

        {info.model_info && (
          <div className="model-details">
            <div className="detail-row">
              <span className="detail-label">Model Name:</span>
              <span className="detail-value">{info.model_info.model_name}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Embedding Dimension:</span>
              <span className="detail-value">{info.model_info.embedding_dimension}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Max Sequence Length:</span>
              <span className="detail-value">{info.model_info.max_sequence_length} tokens</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Device:</span>
              <span className="detail-value">{info.model_info.device}</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Model Loaded:</span>
              <span className="detail-value">
                {info.model_info.model_loaded ? '✅ Yes' : '❌ No'}
              </span>
            </div>
          </div>
        )}

        {info.error && (
          <div className="error-message">
            <span className="error-icon">⚠️</span>
            <span>{info.error}</span>
          </div>
        )}

        <div className="info-note">
          <strong>💡 What are embeddings?</strong>
          <p>
            Embeddings convert text into vectors of numbers that capture semantic meaning. 
            Similar texts have similar vectors, enabling semantic search.
          </p>
        </div>
      </div>
    </div>
  );
}

export default ModelInfo;
