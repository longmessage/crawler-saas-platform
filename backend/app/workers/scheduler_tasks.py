"""
Scheduler Tasks - Celery Periodic Tasks
"""
from celery import Task
from datetime import datetime, timedelta

from app.workers.celery_worker import celery_app
from app.database.db import AsyncSessionLocal
from app.models import CrawlTask


@celery_app.task(name="app.workers.scheduler_tasks.cleanup_old_tasks")
def cleanup_old_tasks():
    """Clean up old completed tasks (run daily)"""
    return asyncio.run(_cleanup_old_tasks())


async def _cleanup_old_tasks():
    async with AsyncSessionLocal() as db:
        from sqlalchemy import select, delete
        from datetime import timedelta
        
        # Delete tasks older than 30 days
        cutoff = datetime.utcnow() - timedelta(days=30)
        
        result = await db.execute(
            delete(CrawlTask).where(
                CrawlTask.created_at < cutoff,
                CrawlTask.status.in_(["completed", "failed", "cancelled"])
            )
        )
        
        await db.commit()
        
        return {"deleted": result.rowcount}


@celery_app.task(name="app.workers.scheduler_tasks.check_scheduled_tasks")
def check_scheduled_tasks():
    """Check and queue due scheduled tasks"""
    return asyncio.run(_check_scheduled_tasks())


async def _check_scheduled_tasks():
    async with AsyncSessionLocal() as db:
        from sqlalchemy import select
        
        # Find pending scheduled tasks that are due
        now = datetime.utcnow()
        
        result = await db.execute(
            select(CrawlTask).where(
                CrawlTask.task_type == "scheduled",
                CrawlTask.status == "pending",
                CrawlTask.next_run <= now
            )
        )
        
        tasks = result.scalars().all()
        
        queued = 0
        for task in tasks:
            # Queue the task
            from app.workers.crawl_tasks import crawl_task
            crawl_task.delay(task.crawler_id, task.user_id)
            queued += 1
        
        return {"queued": queued}
