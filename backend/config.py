"""
Configuration management for ResearchMate AI backend.

Uses pydantic-settings to load configuration from environment variables.
Values can be set in .env file or as system environment variables.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Default values are provided for development. Production deployments
    should override these via environment variables or .env file.
    """
    
    # Application metadata
    app_name: str = "ResearchMate AI"
    app_version: str = "0.1.0"
    environment: str = "development"
    
    # Database configuration
    # SQLite is used for simplicity in this learning project
    # Production systems might use PostgreSQL
    database_url: str = "sqlite:///./researchmate.db"
    
    # API configuration
    api_prefix: str = "/api"
    
    # CORS configuration
    # Can be set as comma-separated string in .env: CORS_ORIGINS=http://localhost:5173,http://localhost:3000
    # Or as JSON array: CORS_ORIGINS=["http://localhost:5173","http://localhost:3000"]
    cors_origins: str = "http://localhost:5173,http://localhost:3000"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from string to list."""
        if isinstance(self.cors_origins, str):
            return [origin.strip() for origin in self.cors_origins.split(",")]
        return self.cors_origins
    
    # LLM Provider Configuration (placeholder for future stages)
    # These will be used when implementing RAG in later stages
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    llm_provider: str = "openai"  # or "anthropic", "local"
    llm_model: str = "gpt-3.5-turbo"
    
    # Embedding Configuration (placeholder for future stages)
    embedding_provider: str = "local"  # or "openai"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Vector Database Configuration (placeholder for future stages)
    vector_db: str = "chromadb"  # or "faiss", "qdrant"
    vector_db_path: str = "./chroma_data"
    
    # Document Processing Configuration (Stage 2)
    upload_dir: str = "./uploads"
    max_file_size_mb: int = 50
    allowed_extensions: str = "pdf,txt,md"
    
    # Chunking Configuration (Stage 2)
    chunk_size: int = 500  # characters
    chunk_overlap: int = 50  # characters
    
    # Embedding Configuration (Stage 3)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384  # all-MiniLM-L6-v2 produces 384-dim vectors
    embedding_batch_size: int = 32  # Number of chunks to encode at once
    embedding_device: str = "cpu"  # "cpu" or "cuda" for GPU
    
    # Vector Database Configuration (Stage 4)
    chroma_persist_directory: str = "./chroma_data"
    chroma_collection_name: str = "researchmate_chunks"
    
    @property
    def allowed_extensions_list(self) -> list[str]:
        """Parse allowed extensions from string to list."""
        return [ext.strip().lower() for ext in self.allowed_extensions.split(",")]
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


# Global settings instance
# This is imported throughout the application to access configuration
settings = Settings()
