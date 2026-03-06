"""
Scheduler Service - Task Scheduling
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import asyncio

from app.database.db import AsyncSessionLocal
from app.models import CrawlTask


class SchedulerService:
    """任务调度服务"""
    
    def __init__(self):
        self.running = False
    
    async def start(self):
        """启动调度器"""
        self.running = True
        while self.running:
            await self.check_scheduled_tasks()
            await asyncio.sleep(60)  # 每分钟检查一次
    
    async def stop(self):
        """停止调度器"""
        self.running = False
    
    async def check_scheduled_tasks(self):
        """检查并执行到期的定时任务"""
        async with AsyncSessionLocal() as db:
            from sqlalchemy import select
            
            now = datetime.utcnow()
            result = await db.execute(
                select(CrawlTask).where(
                    CrawlTask.task_type == "scheduled",
                    CrawlTask.status == "pending",
                    CrawlTask.next_run <= now
                )
            )
            tasks = result.scalars().all()
            
            for task in tasks:
                await self.queue_task(task.id)
    
    async def queue_task(self, task_id: int):
        """将任务加入队列"""
        async with AsyncSessionLocal() as db:
            from sqlalchemy import select, update
            
            result = await db.execute(
                select(CrawlTask).where(CrawlTask.id == task_id)
            )
            task = result.scalar_one_or_none()
            
            if task:
                task.status = "running"
                task.started_at = datetime.utcnow()
                await db.commit()
                
                # TODO: 加入 Celery 队列
                # from app.workers.crawl_tasks import crawl_task
                # crawl_task.delay(task.crawler_id, task.user_id)
    
    async def schedule_task(
        self,
        crawler_id: int,
        user_id: int,
        schedule_type: str,
        schedule_config: Dict[str, Any]
    ) -> CrawlTask:
        """创建定时任务"""
        async with AsyncSessionLocal() as db:
            task = CrawlTask(
                crawler_id=crawler_id,
                user_id=user_id,
                task_type="scheduled",
                schedule_type=schedule_type,
                schedule_config=schedule_config,
                status="pending"
            )
            
            # 计算下次执行时间
            task.next_run = self._calculate_next_run(schedule_type, schedule_config)
            
            db.add(task)
            await db.commit()
            await db.refresh(task)
            
            return task
    
    def _calculate_next_run(self, schedule_type: str, config: Dict) -> datetime:
        """计算下次执行时间"""
        now = datetime.utcnow()
        
        if schedule_type == "interval":
            interval_seconds = config.get("interval", 3600)
            return now + timedelta(seconds=interval_seconds)
        
        elif schedule_type == "cron":
            # 简化实现
            return now + timedelta(hours=1)
        
        return now
    
    async def cancel_scheduled_task(self, task_id: int) -> bool:
        """取消定时任务"""
        async with AsyncSessionLocal() as db:
            from sqlalchemy import select, update
            
            result = await db.execute(
                select(CrawlTask).where(CrawlTask.id == task_id)
            )
            task = result.scalar_one_or_none()
            
            if task and task.status == "pending":
                task.status = "cancelled"
                await db.commit()
                return True
            
            return False


# Singleton
scheduler_service = SchedulerService()
