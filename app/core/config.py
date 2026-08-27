from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str = "change-this-development-secret"
    ACCESS_TOKEN_MINUTES: int = 60
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str = ""
    QDRANT_COLLECTION_NAME: str = "resumes"
    QDRANT_TIMEOUT_SECONDS: float = 3.0
    VECTOR_STORE_PROVIDER: str = "memory"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_PROVIDER: str = "test"
    EMBEDDING_DIMENSION: int = 384
    EMBEDDING_ALLOW_DOWNLOADS: bool = False
    LLM_PROVIDER: str = "mock"
    LLM_MODEL: str = "mock-model"
    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = "https://api.openai.com/v1"
    LLM_TIMEOUT_SECONDS: float = 20.0
    LLM_MAX_RETRIES: int = 2
    PROFILE_COMPLETENESS_THRESHOLD: float = 70.0
    MIN_ASSESSMENT_QUESTIONS: int = 3
    MAX_ASSESSMENT_QUESTIONS: int = 6
    MIN_COMPETENCIES_COVERED: int = 3
    TECHNICAL_WEIGHT: float = 0.35
    PRACTICAL_WEIGHT: float = 0.20
    COMMUNICATION_WEIGHT: float = 0.15
    EVIDENCE_WEIGHT: float = 0.15
    PROFILE_WEIGHT: float = 0.15
    UPLOAD_DIR: Path = Path("uploads")
    MAX_UPLOAD_BYTES: int = 10 * 1024 * 1024

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()
