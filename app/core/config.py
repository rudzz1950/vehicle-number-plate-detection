from pydantic_settings import BaseSettings
from typing import List, Optional
import os
from pathlib import Path

class Settings(BaseSettings):
    class Config:
        env_file = ".env"
        case_sensitive = True
    # Application settings
    APP_NAME: str = "ALPR System"
    DEBUG: bool = True
    USE_GPU: bool = False
    
    # API settings
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "your-secret-key-here"  # Change this in production
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # Database settings
    DATABASE_URL: str = "sqlite:///./alpr.db"
    
    # File storage
    UPLOAD_FOLDER: str = "static/uploads"
    RESULT_FOLDER: str = "static/results"
    
    # CORS settings
    BACKEND_CORS_ORIGINS: List[str] = ["*"]
    
    # Model settings
    MODEL_PATH: str = "best_ALPR_SET3_nosimp.onnx"
    
    class Config:
        case_sensitive = True
        env_file = ".env"

# Create instance
settings = Settings()

# Create necessary directories
Path(settings.UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
Path(settings.RESULT_FOLDER).mkdir(parents=True, exist_ok=True)
