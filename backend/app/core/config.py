from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "Red Search"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "postgresql://username:password@localhost:5432/red_search"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Elasticsearch
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    
    # Milvus
    MILVUS_HOST: str = "localhost"
    MILVUS_PORT: int = 19530
    
    # DeepSeek API
    DEEPSEEK_API_KEY: str = "sk-67f0e8fb373e49babefef86cba4bac4f"
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # File Upload
    UPLOAD_DIR: str = "./uploads"
    MAX_FILE_SIZE: str = "50MB"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Recommendation Settings
    DEFAULT_RECOMMENDATION_COUNT: int = 20
    MAX_RECOMMENDATION_COUNT: int = 100
    SIMILARITY_THRESHOLD: float = 0.6
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()