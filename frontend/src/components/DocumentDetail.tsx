import { useState, useEffect } from 'react';
import { getDocument, getDocumentChunks } from '../services/api';
import { DocumentDetailResponse, DocumentChunksResponse } from '../types/api';
import './DocumentDetail.css';

interface DocumentDetailProps {
  documentId: number;
  onBack: () => void;
}

function DocumentDetail({ documentId, onBack }: DocumentDetailProps) {
  const [detail, setDetail] = useState<DocumentDetailResponse | null>(null);
  const [chunks, setChunks] = useState<DocumentChunksResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentPage, setCurrentPage] = useState(0);
  const chunksPerPage = 10;

  useEffect(() => {
    loadDocumentDetail();
  }, [documentId]);

  useEffect(() => {
    if (detail) {
      loadChunks(currentPage);
    }
  }, [currentPage, detail]);

  const loadDocumentDetail = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await getDocument(documentId);
      setDetail(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load document');
    } finally {
      setIsLoading(false);
    }
  };

  const loadChunks = async (page: number) => {
    try {
      const skip = page * chunksPerPage;
      const data = await getDocumentChunks(documentId, skip, chunksPerPage);
      setChunks(data);
    } catch (err) {
      console.error('Failed to load chunks:', err);
    }
  };

  const handlePreviousPage = () => {
    if (currentPage > 0) {
      setCurrentPage(currentPage - 1);
    }
  };

  const handleNextPage = () => {
    if (chunks && (currentPage + 1) * chunksPerPage < chunks.total_chunks) {
      setCurrentPage(currentPage + 1);
    }
  };

  const parseMetadata = (metadataString: string | null): Record<string, any> => {
    if (!metadataString) return {};
    try {
      return JSON.parse(metadataString);
    } catch {
      return {};
    }
  };

  if (isLoading) {
    return (
      <div className="document-detail">
        <button className="btn-back" onClick={onBack}>← Back to Library</button>
        <div className="loading-state">
          <div className="loading-spinner">⏳</div>
          <p>Loading document details...</p>
        </div>
      </div>
    );
  }

  if (error || !detail) {
    return (
      <div className="document-detail">
        <button className="btn-back" onClick={onBack}>← Back to Library</button>
        <div className="error-state">
          <div className="error-icon">❌</div>
          <p>{error || 'Document not found'}</p>
        </div>
      </div>
    );
  }

  const metadata = parseMetadata(detail.document.processing_metadata);
  const totalPages = chunks ? Math.ceil(chunks.total_chunks / chunksPerPage) : 0;

  return (
    <div className="document-detail">
      <button className="btn-back" onClick={onBack}>← Back to Library</button>

      <div className="detail-header">
        <h1 className="detail-title">{detail.document.original_name}</h1>
        <div className="detail-meta">
          <span className="meta-badge">{detail.document.file_type.toUpperCase()}</span>
          <span className="meta-badge">{(detail.document.file_size / 1024).toFixed(1)} KB</span>
          <span className="meta-badge">✅ {detail.document.status}</span>
        </div>
      </div>

      <div className="detail-sections">
        {/* Extraction Summary */}
        <div className="detail-section">
          <h2 className="section-title">📊 Extraction Summary</h2>
          <div className="info-grid">
            <div className="info-item">
              <span className="info-label">Upload Date:</span>
              <span className="info-value">
                {new Date(detail.document.upload_date).toLocaleString()}
              </span>
            </div>
            {detail.document.processed_date && (
              <div className="info-item">
                <span className="info-label">Processed Date:</span>
                <span className="info-value">
                  {new Date(detail.document.processed_date).toLocaleString()}
                </span>
              </div>
            )}
            {metadata.char_count && (
              <div className="info-item">
                <span className="info-label">Characters Extracted:</span>
                <span className="info-value">{metadata.char_count.toLocaleString()}</span>
              </div>
            )}
            {metadata.word_count && (
              <div className="info-item">
                <span className="info-label">Word Count:</span>
                <span className="info-value">{metadata.word_count.toLocaleString()}</span>
              </div>
            )}
            {metadata.page_count && (
              <div className="info-item">
                <span className="info-label">Pages:</span>
                <span className="info-value">{metadata.page_count}</span>
              </div>
            )}
            {metadata.extraction_method && (
              <div className="info-item">
                <span className="info-label">Extraction Method:</span>
                <span className="info-value">{metadata.extraction_method}</span>
              </div>
            )}
          </div>
        </div>

        {/* Chunk Statistics */}
        <div className="detail-section">
          <h2 className="section-title">🧩 Chunk Statistics</h2>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-value">{detail.chunk_stats.total_chunks}</div>
              <div className="stat-label">Total Chunks</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{Math.round(detail.chunk_stats.avg_chunk_size)}</div>
              <div className="stat-label">Avg Chunk Size (chars)</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{detail.chunk_stats.total_chars.toLocaleString()}</div>
              <div className="stat-label">Total Characters</div>
            </div>
            {detail.chunk_stats.pages_found > 0 && (
              <div className="stat-card">
                <div className="stat-value">{detail.chunk_stats.pages_found}</div>
                <div className="stat-label">Pages Found</div>
              </div>
            )}
            {detail.chunk_stats.sections_found > 0 && (
              <div className="stat-card">
                <div className="stat-value">{detail.chunk_stats.sections_found}</div>
                <div className="stat-label">Sections Found</div>
              </div>
            )}
          </div>
        </div>

        {/* Chunks Viewer */}
        <div className="detail-section">
          <h2 className="section-title">📄 Document Chunks</h2>
          
          {chunks && chunks.chunks.length > 0 ? (
            <>
              <div className="chunks-info">
                <span>Showing chunks {currentPage * chunksPerPage + 1} - {Math.min((currentPage + 1) * chunksPerPage, chunks.total_chunks)} of {chunks.total_chunks}</span>
              </div>

              <div className="chunks-list">
                {chunks.chunks.map((chunk) => (
                  <div key={chunk.id} className="chunk-item">
                    <div className="chunk-header">
                      <span className="chunk-index">Chunk {chunk.chunk_index + 1}</span>
                      <div className="chunk-meta">
                        {chunk.source_page && (
                          <span className="chunk-badge">📄 Page {chunk.source_page}</span>
                        )}
                        {chunk.source_section && (
                          <span className="chunk-badge">📑 {chunk.source_section}</span>
                        )}
                        <span className="chunk-badge">{chunk.char_count} chars</span>
                        {chunk.has_embedding && (
                          <span className="chunk-badge embedding-badge">
                            ✨ Embedded ({chunk.embedding_model})
                          </span>
                        )}
                      </div>
                    </div>
                    <div className="chunk-content">{chunk.content}</div>
                  </div>
                ))}
              </div>

              {totalPages > 1 && (
                <div className="pagination">
                  <button
                    className="btn-pagination"
                    onClick={handlePreviousPage}
                    disabled={currentPage === 0}
                  >
                    ← Previous
                  </button>
                  <span className="pagination-info">
                    Page {currentPage + 1} of {totalPages}
                  </span>
                  <button
                    className="btn-pagination"
                    onClick={handleNextPage}
                    disabled={currentPage >= totalPages - 1}
                  >
                    Next →
                  </button>
                </div>
              )}
            </>
          ) : (
            <p className="no-chunks">No chunks available</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default DocumentDetail;
