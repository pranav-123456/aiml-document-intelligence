import { Document } from '../types/api';
import './DocumentList.css';

interface DocumentListProps {
  documents: Document[];
  onSelectDocument: (documentId: number) => void;
  onDeleteDocument: (documentId: number) => void;
}

function DocumentList({ documents, onSelectDocument, onDeleteDocument }: DocumentListProps) {
  const formatDate = (dateString: string | null): string => {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
  };

  const getStatusBadge = (status: string) => {
    const badges = {
      uploaded: { emoji: '⬆️', text: 'Uploaded', className: 'status-uploaded' },
      processing: { emoji: '⏳', text: 'Processing', className: 'status-processing' },
      ready: { emoji: '✅', text: 'Ready', className: 'status-ready' },
      failed: { emoji: '❌', text: 'Failed', className: 'status-failed' },
    };
    return badges[status as keyof typeof badges] || badges.uploaded;
  };

  const getFileTypeIcon = (fileType: string) => {
    const icons: Record<string, string> = {
      pdf: '📕',
      txt: '📄',
      md: '📝',
    };
    return icons[fileType] || '📄';
  };

  if (documents.length === 0) {
    return (
      <div className="empty-state">
        <div className="empty-state-icon">📚</div>
        <h2>No Documents Yet</h2>
        <p>Upload your first research document to get started</p>
      </div>
    );
  }

  return (
    <div className="document-list">
      <div className="document-list-header">
        <h2>Your Documents ({documents.length})</h2>
      </div>

      <div className="documents-grid">
        {documents.map((doc) => {
          const statusBadge = getStatusBadge(doc.status);
          
          return (
            <div key={doc.id} className="document-card">
              <div className="document-card-header">
                <span className="file-icon">{getFileTypeIcon(doc.file_type)}</span>
                <div className="document-info">
                  <h3 className="document-name" title={doc.original_name}>
                    {doc.original_name}
                  </h3>
                  <div className="document-meta">
                    <span className="meta-item">{formatFileSize(doc.file_size)}</span>
                    <span className="meta-separator">•</span>
                    <span className="meta-item">{doc.file_type.toUpperCase()}</span>
                    {doc.chunk_count > 0 && (
                      <>
                        <span className="meta-separator">•</span>
                        <span className="meta-item">{doc.chunk_count} chunks</span>
                      </>
                    )}
                  </div>
                </div>
              </div>

              <div className="document-status">
                <span className={`status-badge ${statusBadge.className}`}>
                  <span className="badge-icon">{statusBadge.emoji}</span>
                  {statusBadge.text}
                </span>
              </div>

              <div className="document-dates">
                <div className="date-item">
                  <span className="date-label">Uploaded:</span>
                  <span className="date-value">{formatDate(doc.upload_date)}</span>
                </div>
                {doc.processed_date && (
                  <div className="date-item">
                    <span className="date-label">Processed:</span>
                    <span className="date-value">{formatDate(doc.processed_date)}</span>
                  </div>
                )}
              </div>

              {doc.error_message && (
                <div className="error-message">
                  <span className="error-icon">⚠️</span>
                  {doc.error_message}
                </div>
              )}

              <div className="document-actions">
                <button
                  className="btn btn-primary"
                  onClick={() => onSelectDocument(doc.id)}
                  disabled={doc.status !== 'ready'}
                >
                  View Details
                </button>
                <button
                  className="btn btn-danger"
                  onClick={() => onDeleteDocument(doc.id)}
                >
                  Delete
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default DocumentList;
