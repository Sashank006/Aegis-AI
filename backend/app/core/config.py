from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://aegis_user:aegis_password@localhost:5432/aegis_ai"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8081"]
    
    # Chicago-specific settings
    DEFAULT_CITY: str = "Chicago"
    DEFAULT_STATE: str = "Illinois"
    DEFAULT_COORDINATES: tuple = (41.8781, -87.6298)  # Chicago center
    DEFAULT_ZOOM: int = 11
    
    # Cloud Storage (Production Ready)
    STORAGE_TYPE: str = "cloud"  # "local" for development, "cloud" for production
    UPLOAD_DIR: str = "uploads"  # Fallback for local development
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    # Cloud Storage Configuration
    CLOUD_STORAGE_PROVIDER: str = "aws"  # "aws", "gcp", "azure", or "cloudinary"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_S3_BUCKET: str = "aegis-ai-images"
    AWS_REGION: str = "us-east-1"
    
    # Alternative: Cloudinary (easier setup, generous free tier)
    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # ML Model
    MODEL_PATH: str = "models/issue_classifier.pth"
    MODEL_CONFIDENCE_THRESHOLD: float = 0.7
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
