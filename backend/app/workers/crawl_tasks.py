"""
Crawl Tasks - Celery Tasks for Running Crawlers
"""
import asyncio
import json
from datetime import datetime
from typing import List, Dict, Any

from celery import Task
from sqlalchemy import select

from app.workers.celery_worker import celery_app
from app.database.db import AsyncSessionLocal
from app.models import Crawler, CrawlTask, Dataset
from app.utils.storage import save_to_s3


class CallbackTask(Task):
    def on_success(self, retval, task_id, args, kwargs):
        """Called on task success"""
        asyncio.run(_update_task_success(task_id, retval))
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Called on task failure"""
        asyncio.run(_update_task_failure(task_id, str(exc)))


async def _update_task_success(task_id: int, result: Dict[str, Any]):
    async with AsyncSessionLocal() as db:
        from sqlalchemy import select
        result_task = await db.execute(select(CrawlTask).where(CrawlTask.celery_task_id == task_id))
        task = result_task.scalar_one_or_none()
        
        if task:
            task.status = "completed"
            task.completed_at = datetime.utcnow()
            task.items_scraped = result.get("items_count", 0)
            task.pages_crawled = result.get("pages_count", 0)
            
            # Update crawler stats
            crawler = await db.execute(select(Crawler).where(Crawler.id == task.crawler_id))
            crawler = crawler.scalar_one_or_none()
            if crawler:
                crawler.total_items += task.items_scraped
            
            await db.commit()


async def _update_task_failure(task_id: int, error: str):
    async with AsyncSessionLocal() as db:
        result_task = await db.execute(select(CrawlTask).where(CrawlTask.celery_task_id == task_id))
        task = result_task.scalar_one_or_none()
        
        if task:
            task.status = "failed"
            task.completed_at = datetime.utcnow()
            task.errors = {"error": error}
            await db.commit()


@celery_app.task(bind=True, base=CallbackTask, name="app.workers.crawl_tasks.crawl_task")
def crawl_task(self, crawler_id: int, user_id: int) -> Dict[str, Any]:
    """Main crawl task - runs the crawler"""
    return asyncio.run(_run_crawler(crawler_id, user_id, self.request.id))


async def _run_crawler(crawler_id: int, user_id: int, celery_task_id: str) -> Dict[str, Any]:
    async with AsyncSessionLocal() as db:
        # Get crawler config
        result = await db.execute(select(Crawler).where(Crawler.id == crawler_id))
        crawler = result.scalar_one_or_none()
        
        if not crawler:
            return {"error": "Crawler not found", "items_count": 0}
        
        # Create task record
        task = CrawlTask(
            crawler_id=crawler_id,
            user_id=user_id,
            task_type="onetime",
            status="running",
            celery_task_id=celery_task_id,
            started_at=datetime.utcnow()
        )
        db.add(task)
        await db.commit()
        await db.refresh(task)
        
        try:
            # Run the crawler
            items = await _execute_crawler(crawler)
            
            # Save results
            if items:
                dataset = await _save_results(db, crawler, task, items)
            
            return {
                "items_count": len(items),
                "pages_count": crawler.pages_crawled if hasattr(crawler, 'pages_crawled') else 1,
                "task_id": task.id
            }
            
        except Exception as e:
            task.status = "failed"
            task.errors = {"error": str(e)}
            await db.commit()
            raise


async def _execute_crawler(crawler: Crawler) -> List[Dict[str, Any]]:
    """Execute the actual crawling logic"""
    from app.crawler_engine.runner import run_spider
    
    items = []
    
    try:
        # Parse selectors
        selectors = crawler.selectors or []
        
        # Run spider
        results = await run_spider(
            url=crawler.start_url,
            selectors=selectors,
            selector_type=crawler.selector_type,
            render_js=crawler.render_javascript,
            wait_for=crawler.wait_for_selector,
            max_pages=crawler.max_pages,
            pagination_config={
                "type": crawler.pagination_type,
                "selector": crawler.pagination_selector
            }
        )
        
        items = results
        
    except Exception as e:
        print(f"Crawl error: {e}")
        raise
    
    return items


async def _save_results(db, crawler: Crawler, task: CrawlTask, items: List[Dict]):
    """Save scraped items to storage"""
    
    # Create dataset record
    dataset = Dataset(
        crawler_id=crawler.id,
        task_id=task.id,
        user_id=crawler.user_id,
        name=f"{crawler.name} - {task.created_at.strftime('%Y%m%d_%H%M%S')}",
        row_count=len(items),
        format="json",
        storage_type="s3"
    )
    
    # Save to S3
    data_json = json.dumps(items, ensure_ascii=False, indent=2)
    storage_path = await save_to_s3(
        data=data_json,
        bucket="crawler-data",
        key=f"user_{crawler.user_id}/crawler_{crawler.id}/task_{task.id}.json"
    )
    
    dataset.storage_path = storage_path
    dataset.file_size_mb = len(data_json) / (1024 * 1024)
    
    db.add(dataset)
    await db.commit()
    
    return dataset


@celery_app.task(name="app.workers.crawl_tasks.test_crawler_task")
def test_crawler_task(crawler_id: int, test_url: str) -> Dict[str, Any]:
    """Test crawler on a specific URL"""
    return asyncio.run(_test_crawler(crawler_id, test_url))


async def _test_crawler(crawler_id: int, test_url: str) -> Dict[str, Any]:
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Crawler).where(Crawler.id == crawler_id))
        crawler = result.scalar_one_or_none()
        
        if not crawler:
            return {"error": "Crawler not found", "data": []}
        
        # Run limited test (1 page)
        items = await _execute_crawler(crawler)
        
        return {
            "data": items[:10],  # Return first 10 items
            "count": len(items)
        }
