"""
Configuration management for the LLM detection API.
"""
from pydantic_settings import BaseSettings
from typing import Dict


class Settings(BaseSettings):
    """Application settings."""

    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True

    # Model settings
    MODEL_NAME: str = "roberta-base-openai-detector"
    MODEL_CACHE_DIR: str = "./model_cache"
    USE_GPU: bool = True
    BATCH_SIZE: int = 16

    # API settings
    MAX_TEXT_LENGTH: int = 50000
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # Logging
    LOG_LEVEL: str = "INFO"

    # Confidence thresholds
    AI_HIGH_THRESHOLD: float = 70.0
    AI_MEDIUM_THRESHOLD: float = 50.0
    AI_LOW_THRESHOLD: float = 30.0

    class Config:
        env_file = ".env"
        case_sensitive = True


# Available models
MODELS: Dict[str, str] = {
    "roberta-base": "roberta-base-openai-detector",
    "roberta-large": "roberta-large-openai-detector"
}


# Global settings instance
settings = Settings()
