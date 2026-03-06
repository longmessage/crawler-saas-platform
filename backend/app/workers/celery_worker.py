"""
Celery Worker Configuration
"""
from celery import Celery
from celery.schedules import crontab

from app.config.settings import settings

# Create Celery app
celery_app = Celery(
    "crawler_saas",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.workers.crawl_tasks",
        "app.workers.scheduler_tasks"
    ]
)

# Configure Celery
celery_app.conf.update(
    # Task settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    
    # Result settings
    result_expires=3600,  # 1 hour
    result_persistent=True,
    
    # Task routing
    task_routes={
        "app.workers.crawl_tasks.*": {"queue": "crawl"},
        "app.workers.scheduler_tasks.*": {"queue": "scheduler"},
    },
    
    # Rate limiting
    task_annotations={
        "app.workers.crawl_tasks.crawl_task": {
            "rate_limit": "100/m"
        }
    },
    
    # Worker settings
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    
    # Beat schedule (for recurring tasks)
    beat_schedule={
        "cleanup-old-tasks": {
            "task": "app.workers.scheduler_tasks.cleanup_old_tasks",
            "schedule": crontab(hour=2, minute=0),  # Daily at 2 AM
        },
        "check-scheduled-tasks": {
            "task": "app.workers.scheduler_tasks.check_scheduled_tasks",
            "schedule": 60,  # Every minute
        },
    }
)


# Import tasks after celery_app is configured
from app.workers import crawl_tasks, scheduler_tasks
