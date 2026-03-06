"""
Crawler Service - Business Logic
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.models import Crawler


class CrawlerService:
    """Crawler business logic"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_crawler(self, crawler_data, user_id: int) -> Crawler:
        """Create a new crawler"""
        crawler = Crawler(
            user_id=user_id,
            project_id=crawler_data.project_id,
            name=crawler_data.name,
            description=crawler_data.description,
            crawler_type=crawler_data.crawler_type,
            start_url=crawler_data.start_url,
            allowed_domains=crawler_data.allowed_domains,
            selectors=[s.model_dump() for s in crawler_data.selectors] if crawler_data.selectors else [],
            selector_type=crawler_data.selector_type,
            pagination_type=crawler_data.pagination_type,
            pagination_selector=crawler_data.pagination_selector,
            max_pages=crawler_data.max_pages,
            render_javascript=crawler_data.render_javascript,
            wait_for_selector=crawler_data.wait_for_selector,
            wait_for_timeout=crawler_data.wait_for_timeout,
            use_proxy=crawler_data.use_proxy,
            requests_per_second=crawler_data.requests_per_second,
            concurrent_requests=crawler_data.concurrent_requests,
        )
        
        self.db.add(crawler)
        await self.db.commit()
        await self.db.refresh(crawler)
        
        return crawler
    
    async def test_crawler(self, crawler, test_url: str):
        """Test a crawler on a URL"""
        from app.crawler_engine.runner import run_spider
        
        selectors = crawler.selectors or []
        
        items = await run_spider(
            url=test_url,
            selectors=selectors,
            selector_type=crawler.selector_type,
            render_js=crawler.render_javascript,
            wait_for=crawler.wait_for_selector,
            max_pages=1,
            pagination_config=None
        )
        
        return items
