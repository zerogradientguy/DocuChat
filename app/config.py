"""Application configuration management."""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Keys
    openrouter_api_key: str = ""

    # Model Configuration
    llm_model: str = "meta-llama/llama-3.2-3b-instruct:free"
    embedding_model: str = "all-MiniLM-L6-v2"

    # OpenRouter Settings
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    app_name: str = "DocuChat"
    app_url: str = "http://localhost:8000"

    # File Upload Settings
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    upload_dir: str = "uploads"

    # RAG Settings
    chunk_size: int = 500
    chunk_overlap: int = 50
    top_k_results: int = 3

    # Vector Store
    vector_store_path: str = "data/vector_store"

    # Application
    debug: bool = False

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
