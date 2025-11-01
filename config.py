"""
Configuration management using Pydantic Settings.
"""

from pydantic_settings import BaseSettings
from pydantic import Field
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Ollama Configuration
    ollama_host: str = Field(
        default="http://localhost:11434", description="Ollama service URL with port"
    )
    ollama_embedding_model: str = Field(
        default="embeddinggemma:latest", description="Ollama embedding model name"
    )
    ollama_llm_model: str = Field(
        default="granite3.1-moe:1b", description="Ollama LLM model name"
    )

    # Qdrant Configuration
    qdrant_host: str = Field(
        default="http://localhost:6333", description="Qdrant service URL with port"
    )
    qdrant_api_key: str = Field(default="", description="Qdrant API key (optional)")
    qdrant_collection_name: str = Field(
        default="documents", description="Qdrant collection name"
    )
    qdrant_vector_size: int = Field(
        default=768, description="Vector embedding dimension size"
    )

    # Flow Configuration
    flow_config_path: str = Field(
        default="data/codeware_bot_flow.json",
        description="Path to flow configuration JSON file",
    )

    # RAG Configuration
    similarity_threshold: float = Field(
        default=0.3,
        description="Minimum similarity score to consider a document relevant for RAG",
    )
    rag_fallback_message: str = Field(
        default=(
            "I apologize, but I don't have enough information in my knowledge base to answer your question. "
            "Please try rephrasing your question or contact our support team for assistance. "
            "You can also try asking about our services like packages, billing, or technical support."
        ),
        description="Fallback message when no relevant documents are found",
    )

    class Config:
        env_file = ".env.prod"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


settings = Settings()
