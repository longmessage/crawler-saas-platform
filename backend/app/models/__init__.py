"""
Database Models - User, Project, Crawler, Task, Dataset
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, ForeignKey, 
    Text, JSON, Enum, Float, Index
)
from sqlalchemy.orm import relationship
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
    plan = Column(String(50), default="free")  # free, basic, pro, enterprise
    quota_crawlers = Column(Integer, default=3)
    quota_tasks_per_day = Column(Integer, default=100)
    quota_storage_mb = Column(Integer, default=100)
    
    # API
    api_key = Column(String(64), unique=True, index=True)
    api_rate_limit = Column(Integer, default=60)  # requests per minute
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Relationships
    projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")
    api_keys = relationship("APIKey", back_populates="user", cascade="all, delete-orphan")
    billing = relationship("BillingAccount", back_populates="user", uselist=False)


class APIKey(Base):
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    key = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(100))
    rate_limit = Column(Integer, default=60)
    is_active = Column(Boolean, default=True)
    last_used = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="api_keys")


class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    
    # Settings
    default_headers = Column(JSON)
    default_cookies = Column(JSON)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="projects")
    crawlers = relationship("Crawler", back_populates="project", cascade="all, delete-orphan")


class Crawler(Base):
    __tablename__ = "crawlers"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    name = Column(String(200), nullable=False)
    description = Column(Text)
    
    # Crawler Config
    crawler_type = Column(String(50))  # generic, ecommerce, news, social, custom
    start_url = Column(Text, nullable=False)
    allowed_domains = Column(JSON)  # list of domains
    deny_domains = Column(JSON)
    
    # Selectors (AI generated or manual)
    selectors = Column(JSON)  # {"title": "//h1", "price": "//span[@class='price']"}
    selector_type = Column(String(20), default="xpath")  # xpath, css, json
    
    # Pagination
    pagination_type = Column(String(20))  # none, next_button, page_number, offset
    pagination_selector = Column(String(500))
    max_pages = Column(Integer, default=10)
    
    # Options
    render_javascript = Column(Boolean, default=False)
    wait_for_selector = Column(String(200))
    wait_for_timeout = Column(Integer, default=5000)
    
    # Proxy
    use_proxy = Column(Boolean, default=False)
    proxy_pool_id = Column(Integer, ForeignKey("proxy_pools.id"))
    
    # Rate Limiting
    requests_per_second = Column(Float, default=1.0)
    concurrent_requests = Column(Integer, default=1)
    
    # Status
    is_active = Column(Boolean, default=True)
    last_run = Column(DateTime)
    total_runs = Column(Integer, default=0)
    total_items = Column(Integer, default=0)
    
    # AI
    ai_generated = Column(Boolean, default=False)
    ai_prompt = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="crawlers")
    owner = relationship("User")
    tasks = relationship("CrawlTask", back_populates="crawler", cascade="all, delete-orphan")
    datasets = relationship("Dataset", back_populates="crawler", cascade="all, delete-orphan")


class CrawlTask(Base):
    __tablename__ = "crawl_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    crawler_id = Column(Integer, ForeignKey("crawlers.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Task Info
    task_type = Column(String(50), default="onetime")  # onetime, scheduled, recurring
    status = Column(String(20), default="pending")  # pending, running, completed, failed, cancelled
    
    # Schedule (for recurring tasks)
    schedule_type = Column(String(20))  # interval, cron
    schedule_config = Column(JSON)  # {"interval": 3600} or {"cron": "0 * * * *"}
    next_run = Column(DateTime)
    
    # Execution
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    duration_seconds = Column(Integer)
    
    # Results
    items_scraped = Column(Integer, default=0)
    pages_crawled = Column(Integer, default=0)
    errors = Column(JSON)
    
    # Celery
    celery_task_id = Column(String(100))
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    crawler = relationship("Crawler", back_populates="tasks")
    owner = relationship("User")


class Dataset(Base):
    __tablename__ = "datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    crawler_id = Column(Integer, ForeignKey("crawlers.id"), nullable=False)
    task_id = Column(Integer, ForeignKey("crawl_tasks.id"))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    name = Column(String(200), nullable=False)
    description = Column(Text)
    
    # Storage
    storage_type = Column(String(20), default="s3")  # s3, local
    storage_path = Column(String(500))
    file_size_mb = Column(Float, default=0)
    row_count = Column(Integer, default=0)
    
    # Schema
    schema = Column(JSON)  # {"fields": [{"name": "title", "type": "string"}]}
    
    # Data Format
    format = Column(String(20), default="json")  # json, csv, jsonl
    
    # Status
    is_processed = Column(Boolean, default=False)
    is_indexed = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    crawler = relationship("Crawler", back_populates="datasets")
    task = relationship("CrawlTask")
    owner = relationship("User")


class ProxyPool(Base):
    __tablename__ = "proxy_pools"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    
    # Proxy Source
    source_type = Column(String(50))  # static, rotating, smartproxy, luminati
    
    # Configuration
    config = Column(JSON)  # {"api_key": "xxx", "pool_size": 100}
    
    # Stats
    total_proxies = Column(Integer, default=0)
    active_proxies = Column(Integer, default=0)
    success_rate = Column(Float, default=0.0)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class BillingAccount(Base):
    __tablename__ = "billing_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    
    # Stripe
    stripe_customer_id = Column(String(100), unique=True)
    stripe_subscription_id = Column(String(100))
    
    # Plan
    plan = Column(String(50), default="free")
    status = Column(String(20), default="active")  # active, cancelled, past_due
    
    # Usage
    monthly_requests = Column(Integer, default=0)
    monthly_storage_mb = Column(Integer, default=0)
    billing_cycle_start = Column(DateTime)
    billing_cycle_end = Column(DateTime)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="billing")


class UsageRecord(Base):
    __tablename__ = "usage_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Usage Type
    resource_type = Column(String(50))  # api_request, storage, compute, proxy
    
    # Amount
    quantity = Column(Integer, default=0)
    unit = Column(String(20))  # request, mb, second, proxy
    
    # Cost
    cost = Column(Float, default=0.0)
    currency = Column(String(3), default="USD")
    
    # Reference
    reference_id = Column(String(100))  # task_id, dataset_id, etc.
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Index for queries
    __table_args__ = (
        Index('ix_usage_user_date', 'user_id', 'created_at'),
    )


# Create indexes
__table_args__ = (
    Index('ix_crawlers_user_status', 'user_id', 'is_active'),
    Index('ix_tasks_user_status', 'user_id', 'status'),
    Index('ix_datasets_user_created', 'user_id', 'created_at'),
)
