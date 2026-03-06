"""
Crawler SaaS Platform - Configuration
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    # App
    APP_NAME: str = "Crawler SaaS Platform"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api"
    
    # Database - Support SQLite for local testing
    DATABASE_URL: str = "sqlite+aiosqlite:///./crawler.db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 3600
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # Elasticsearch
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    ELASTICSEARCH_INDEX: str = "crawler_data"
    
    # MinIO/S3
    S3_ENDPOINT: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET: str = "crawler-data"
    S3_SECURE: bool = False
    
    # Auth
    SECRET_KEY: str = "dev-secret-key-for-testing-only"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    # Crawler
    DEFAULT_USER_AGENT: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    PROXY_POOL_ENABLED: bool = False
    MAX_CONCURRENT_TASKS: int = 10
    TASK_TIMEOUT: int = 300
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8000"]
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    def __init__(self, **kwargs):
        # Override DATABASE_URL from environment if set
        if 'DATABASE_URL' in os.environ:
            kwargs['DATABASE_URL'] = os.environ['DATABASE_URL']
        super().__init__(**kwargs)


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
