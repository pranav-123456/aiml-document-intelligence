/**
 * API service layer for ResearchMate AI.
 * All backend communication goes through these functions.
 */

import {
  UploadResponse,
  ListDocumentsResponse,
  DocumentDetailResponse,
  DocumentChunksResponse,
  DeleteResponse,
  EmbeddingInfoResponse,
  InspectRequest,
  InspectResponse,
  SimilarityRequest,
  SimilarityResponse,
  ExperimentRequest,
  ExperimentResponse,
  SearchRequest,
  SearchResponse,
  SearchStatsResponse,
  SearchExperimentRequest,
  SearchExperimentResponse,
} from '../types/api';

const API_BASE = '/api';

/**
 * Generic fetch wrapper with error handling.
 */
async function fetchAPI<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({
      detail: `HTTP ${response.status}: ${response.statusText}`,
    }));
    throw new Error(error.detail || 'Request failed');
  }

  return response.json();
}

// ========================================
// Document API
// ========================================

/**
 * Upload a document file.
 */
export async function uploadDocument(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE}/documents/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({
      detail: `HTTP ${response.status}: ${response.statusText}`,
    }));
    throw new Error(error.detail || 'Upload failed');
  }

  return response.json();
}

/**
 * List all documents with optional status filter.
 */
export async function listDocuments(
  status?: string
): Promise<ListDocumentsResponse> {
  const params = new URLSearchParams();
  if (status) {
    params.append('status', status);
  }

  const query = params.toString();
  return fetchAPI(`/documents${query ? `?${query}` : ''}`);
}

/**
 * Get detailed document information.
 */
export async function getDocument(
  documentId: number
): Promise<DocumentDetailResponse> {
  return fetchAPI(`/documents/${documentId}`);
}

/**
 * Get document chunks with pagination.
 */
export async function getDocumentChunks(
  documentId: number,
  skip: number = 0,
  limit: number = 50
): Promise<DocumentChunksResponse> {
  return fetchAPI(`/documents/${documentId}/chunks?skip=${skip}&limit=${limit}`);
}

/**
 * Delete a document.
 */
export async function deleteDocument(
  documentId: number
): Promise<DeleteResponse> {
  return fetchAPI(`/documents/${documentId}`, {
    method: 'DELETE',
  });
}

// ========================================
// Embedding API
// ========================================

/**
 * Get embedding model information.
 */
export async function getEmbeddingInfo(): Promise<EmbeddingInfoResponse> {
  return fetchAPI('/embeddings/info');
}

/**
 * Inspect text and get its embedding with statistics.
 */
export async function inspectText(
  request: InspectRequest
): Promise<InspectResponse> {
  return fetchAPI('/embeddings/inspect', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

/**
 * Calculate similarity between two texts.
 */
export async function calculateSimilarity(
  request: SimilarityRequest
): Promise<SimilarityResponse> {
  return fetchAPI('/embeddings/similarity', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

/**
 * Run similarity experiment with related and unrelated texts.
 */
export async function runExperiment(
  request: ExperimentRequest
): Promise<ExperimentResponse> {
  return fetchAPI('/embeddings/experiment', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

// ========================================
// Search API (Stage 4)
// ========================================

/**
 * Perform semantic search across documents.
 */
export async function semanticSearch(
  request: SearchRequest
): Promise<SearchResponse> {
  return fetchAPI('/search/semantic', {
    method: 'POST',
    body: JSON.stringify(request),
  });
}

/**
 * Get vector store statistics.
 */
export async function getSearchStats(): Promise<SearchStatsResponse> {
  return fetchAPI('/search/stats');
}

/**
 * Run search experiment comparing two queries.
 */
export async function searchExperiment(
  request: SearchExperimentRequest
): Promise<SearchExperimentResponse> {
  const params = new URLSearchParams({
    query1: request.query1,
    query2: request.query2,
    top_k: request.top_k.toString(),
  });
  
  return fetchAPI(`/search/experiment?${params.toString()}`, {
    method: 'POST',
  });
}
