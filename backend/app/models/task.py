"""
Database Models - Task Model
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON

from app.database.db import Base


class CrawlTask(Base):
    __tablename__ = "crawl_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    crawler_id = Column(Integer, ForeignKey("crawlers.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    task_type = Column(String(50), default="onetime")
    status = Column(String(20), default="pending")
    schedule_type = Column(String(20))
    schedule_config = Column(JSON)
    next_run = Column(DateTime)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    duration_seconds = Column(Integer)
    items_scraped = Column(Integer, default=0)
    pages_crawled = Column(Integer, default=0)
    errors = Column(JSON)
    celery_task_id = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
