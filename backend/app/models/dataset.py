"""
Database Models - Dataset Model
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON, Float, Boolean

from app.database.db import Base


class Dataset(Base):
    __tablename__ = "datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    crawler_id = Column(Integer, ForeignKey("crawlers.id"), nullable=False)
    task_id = Column(Integer, ForeignKey("crawl_tasks.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    storage_type = Column(String(20), default="s3")
    storage_path = Column(String(500))
    file_size_mb = Column(Float, default=0)
    row_count = Column(Integer, default=0)
    schema = Column(JSON)
    format = Column(String(20), default="json")
    is_processed = Column(Boolean, default=False)
    is_indexed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ProxyPool(Base):
    __tablename__ = "proxy_pools"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    source_type = Column(String(50))
    config = Column(JSON)
    total_proxies = Column(Integer, default=0)
    active_proxies = Column(Integer, default=0)
    success_rate = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class BillingAccount(Base):
    __tablename__ = "billing_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    stripe_customer_id = Column(String(100), unique=True)
    stripe_subscription_id = Column(String(100))
    plan = Column(String(50), default="free")
    status = Column(String(20), default="active")
    monthly_requests = Column(Integer, default=0)
    monthly_storage_mb = Column(Integer, default=0)
    billing_cycle_start = Column(DateTime)
    billing_cycle_end = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class UsageRecord(Base):
    __tablename__ = "usage_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    resource_type = Column(String(50))
    quantity = Column(Integer, default=0)
    unit = Column(String(20))
    cost = Column(Float, default=0.0)
    currency = Column(String(3), default="USD")
    reference_id = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
