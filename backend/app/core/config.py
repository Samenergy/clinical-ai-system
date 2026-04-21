from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # App settings
    APP_NAME: str = "Clinical AI System"
    DEBUG: bool = True
    VERSION: str = "1.0.0"
    
    # CORS settings
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # Database settings
    DATABASE_URL: str = "sqlite:///./clinical_ai.db"
    
    # Celery settings
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # ASR settings
    ASR_MODEL_PATH: str = "models/asr/"
    ASR_LANGUAGE: str = "en"
    
    # File upload settings
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    UPLOAD_DIR: str = "uploads/"
    
    # Quality gate settings
    MIN_AUDIO_DURATION: float = 10.0  # seconds
    MAX_AUDIO_DURATION: float = 3600.0  # seconds (1 hour)
    
    class Config:
        env_file = ".env"

settings = Settings()
