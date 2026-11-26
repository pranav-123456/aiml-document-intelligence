import { useState, useEffect } from 'react';
import { listDocuments, deleteDocument } from '../services/api';
import { Document } from '../types/api';
import DocumentUpload from '../components/DocumentUpload';
import DocumentList from '../components/DocumentList';
import DocumentDetail from '../components/DocumentDetail';
import './Library.css';

function Library() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedDocumentId, setSelectedDocumentId] = useState<number | null>(null);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState<number | null>(null);

  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await listDocuments();
      setDocuments(response.documents);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load documents');
    } finally {
      setIsLoading(false);
    }
  };

  const handleUploadSuccess = () => {
    loadDocuments();
  };

  const handleSelectDocument = (documentId: number) => {
    setSelectedDocumentId(documentId);
  };

  const handleBackToList = () => {
    setSelectedDocumentId(null);
    loadDocuments(); // Refresh in case anything changed
  };

  const handleDeleteClick = (documentId: number) => {
    setShowDeleteConfirm(documentId);
  };

  const handleConfirmDelete = async (documentId: number) => {
    try {
      await deleteDocument(documentId);
      setShowDeleteConfirm(null);
      loadDocuments();
    } catch (err) {
      alert(err instanceof Error ? err.message : 'Failed to delete document');
    }
  };

  const handleCancelDelete = () => {
    setShowDeleteConfirm(null);
  };

  // Show document detail view
  if (selectedDocumentId !== null) {
    return <DocumentDetail documentId={selectedDocumentId} onBack={handleBackToList} />;
  }

  return (
    <div>
      <h1 className="page-title">Library</h1>

      <DocumentUpload onUploadSuccess={handleUploadSuccess} />

      {isLoading ? (
        <div className="loading-state">
          <div className="loading-spinner">⏳</div>
          <p>Loading documents...</p>
        </div>
      ) : error ? (
        <div className="error-state">
          <div className="error-icon">❌</div>
          <p>{error}</p>
          <button onClick={loadDocuments} className="btn-retry">
            Retry
          </button>
        </div>
      ) : (
        <DocumentList
          documents={documents}
          onSelectDocument={handleSelectDocument}
          onDeleteDocument={handleDeleteClick}
        />
      )}

      {/* Delete Confirmation Modal */}
      {showDeleteConfirm !== null && (
        <div className="modal-overlay" onClick={handleCancelDelete}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <h2>Confirm Delete</h2>
            <p>
              Are you sure you want to delete this document? This will also delete all associated
              chunks and embeddings. This action cannot be undone.
            </p>
            <div className="modal-actions">
              <button className="btn btn-secondary" onClick={handleCancelDelete}>
                Cancel
              </button>
              <button
                className="btn btn-danger"
                onClick={() => handleConfirmDelete(showDeleteConfirm)}
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default Library;
