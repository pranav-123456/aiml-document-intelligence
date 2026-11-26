/**
 * TypeScript interfaces for ResearchMate AI API responses.
 * These match the backend Pydantic models and SQLAlchemy to_dict() methods.
 */

export type DocumentStatus = 'uploaded' | 'processing' | 'ready' | 'failed';

export interface Document {
  id: number;
  filename: string;
  original_name: string;
  file_type: string;
  file_size: number;
  status: DocumentStatus;
  upload_date: string;
  processed_date: string | null;
  processing_metadata: string | null;
  error_message: string | null;
  chunk_count: number;
}

export interface ChunkMetadata {
  chunk_index: number;
  char_count: number;
  start_char?: number;
  end_char?: number;
  extraction_confidence?: number;
}

export interface Chunk {
  id: number;
  document_id: number;
  chunk_index: number;
  char_count: number;
  token_count: number | null;
  source_page: string | null;
  source_section: string | null;
  chunk_metadata: ChunkMetadata | null;
  has_embedding: boolean;
  embedding_model: string | null;
  content: string;
  content_preview: string;
  embedding?: number[];
  embedding_dimension?: number;
}

export interface UploadResponse {
  message: string;
  document: Document;
  chunk_count: number;
}

export interface ListDocumentsResponse {
  documents: Document[];
  total: number;
}

export interface ChunkStats {
  total_chunks: number;
  total_chars: number;
  avg_chunk_size: number;
  pages_found: number;
  sections_found: number;
}

export interface DocumentDetailResponse {
  document: Document;
  extraction_metadata: Record<string, any>;
  chunk_stats: ChunkStats;
  sample_chunks: Chunk[];
}

export interface DocumentChunksResponse {
  document_id: number;
  document_name: string;
  total_chunks: number;
  returned: number;
  skip: number;
  limit: number;
  chunks: Chunk[];
}

export interface DeleteResponse {
  message: string;
  file_deleted: boolean;
}

// Embedding API types
export interface ModelInfo {
  model_name: string;
  embedding_dimension: number;
  max_sequence_length: number;
  device: string;
  model_loaded: boolean;
}

export interface EmbeddingInfoResponse {
  status: 'ready' | 'not_loaded' | 'error';
  model_info: ModelInfo;
  error?: string;
}

export interface InspectRequest {
  text: string;
}

export interface InspectResponse {
  text: string;
  embedding_full: number[];
  embedding_preview: number[];
  statistics: {
    dimension: number;
    text_length: number;
    vector_norm: number;
    min_value: number;
    max_value: number;
    mean_value: number;
    std_value: number;
  };
  explanation: {
    what_is_this: string;
    dimension: string;
    normalized: string;
    values_range: string;
  };
}

export interface SimilarityRequest {
  text1: string;
  text2: string;
}

export interface SimilarityResponse {
  text1: string;
  text2: string;
  similarity: number;
  interpretation: string;
  embeddings: {
    text1_embedding_preview: number[];
    text2_embedding_preview: number[];
    dimension: number;
  };
  explanation: {
    what_is_similarity: string;
    range: string;
    search_use: string;
  };
}

export interface ExperimentRequest {
  related_text1: string;
  related_text2: string;
  unrelated_text: string;
}

export interface ExperimentResponse {
  texts: {
    related_1: string;
    related_2: string;
    unrelated: string;
  };
  similarities: {
    related_1_vs_related_2: {
      score: number;
      expected: string;
    };
    related_1_vs_unrelated: {
      score: number;
      expected: string;
    };
    related_2_vs_unrelated: {
      score: number;
      expected: string;
    };
  };
  analysis: {
    related_pair_similarity: number;
    related_vs_unrelated_avg: number;
    ratio: number | string;
    conclusion: string;
  };
  learning_note: {
    key_insight: string;
    explanation: string;
    why_it_works: string;
  };
}

// Search API types (Stage 4)
export interface SearchRequest {
  query: string;
  top_k: number;
  document_id?: number;
}

export interface SearchResultItem {
  chunk_id: number;
  document_id: number;
  document_name: string;
  content: string;
  score: number;
  distance: number;
  chunk_index: number;
  source_page: string | null;
  source_section: string | null;
}

export interface SearchResponse {
  query: string;
  results: SearchResultItem[];
  total_results: number;
  search_time_ms: number;
  embedding_model: string;
  top_k: number;
}

export interface CollectionInfo {
  collection_name: string;
  persist_directory: string;
  total_chunks: number;
  embedding_dimension: number;
  embedding_model: string;
  sample_chunk: any;
}

export interface HealthInfo {
  status: string;
  collection_name: string;
  total_chunks: number;
  heartbeat: number | null;
}

export interface SearchStatsResponse {
  collection_info: CollectionInfo;
  health: HealthInfo;
  config: {
    embedding_model: string;
    embedding_dimension: number;
    collection_name: string;
    persist_directory: string;
  };
}

export interface SearchExperimentRequest {
  query1: string;
  query2: string;
  top_k: number;
}

export interface ExperimentResult {
  chunk_id: number;
  score: number;
  content_preview: string;
  in_both: boolean;
}

export interface SearchExperimentResponse {
  query1: string;
  query2: string;
  query_similarity: number;
  query_similarity_explanation: string;
  results1: ExperimentResult[];
  results2: ExperimentResult[];
  overlapping_chunks: number;
  overlap_percentage: number;
}
