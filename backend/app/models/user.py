"""
Database Models - User Model
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
import enum

from app.database.db import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    ENTERPRISE = "enterprise"
    USER = "user"
    FREE_TIER = "free_tier"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(200))
    role = Column(Enum(UserRole), default=UserRole.FREE_TIER)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # Subscription
    plan = Column(String(50), default="free")
    quota_crawlers = Column(Integer, default=3)
    quota_tasks_per_day = Column(Integer, default=100)
    quota_storage_mb = Column(Integer, default=100)
    
    # API
    api_key = Column(String(64), unique=True, index=True)
    api_rate_limit = Column(Integer, default=60)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime)
