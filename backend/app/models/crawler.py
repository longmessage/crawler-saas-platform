"""
Database Models - Crawler Model
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON, Float

from app.database.db import Base


class Crawler(Base):
    __tablename__ = "crawlers"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    name = Column(String(200), nullable=False)
    description = Column(Text)
    crawler_type = Column(String(50), default="generic")
    start_url = Column(Text, nullable=False)
    allowed_domains = Column(JSON)
    deny_domains = Column(JSON)
    selectors = Column(JSON)
    selector_type = Column(String(20), default="css")
    pagination_type = Column(String(20))
    pagination_selector = Column(String(500))
    max_pages = Column(Integer, default=10)
    render_javascript = Column(Boolean, default=False)
    wait_for_selector = Column(String(200))
    wait_for_timeout = Column(Integer, default=5000)
    use_proxy = Column(Boolean, default=False)
    requests_per_second = Column(Float, default=1.0)
    concurrent_requests = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    ai_generated = Column(Boolean, default=False)
    ai_prompt = Column(Text)
    last_run = Column(DateTime)
    total_runs = Column(Integer, default=0)
    total_items = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
