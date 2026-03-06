"""
API - Task Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional

from app.database.db import get_db
from app.config.security import get_current_active_user
from app.models import User
from app.models import CrawlTask, Crawler
from app.schemas import TaskCreate, TaskResponse, TaskListResponse

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Verify crawler belongs to user
    result = await db.execute(
        select(Crawler).where(
            Crawler.id == task_data.crawler_id,
            Crawler.user_id == current_user.id
        )
    )
    crawler = result.scalar_one_or_none()
    
    if not crawler:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crawler not found"
        )
    
    # Create task
    task = CrawlTask(
        crawler_id=task_data.crawler_id,
        user_id=current_user.id,
        task_type=task_data.task_type,
        schedule_type=task_data.schedule_type,
        schedule_config=task_data.schedule_config,
        status="pending"
    )
    
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    return task


@router.get("", response_model=TaskListResponse)
async def list_tasks(
    crawler_id: int = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = select(CrawlTask).where(CrawlTask.user_id == current_user.id)
    
    if crawler_id:
        query = query.where(CrawlTask.crawler_id == crawler_id)
    
    if status_filter:
        query = query.where(CrawlTask.status == status_filter)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar()
    
    # Get paginated results
    query = query.order_by(CrawlTask.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    tasks = result.scalars().all()
    
    return {
        "items": tasks,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = await db.execute(
        select(CrawlTask).where(
            CrawlTask.id == task_id,
            CrawlTask.user_id == current_user.id
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = await db.execute(
        select(CrawlTask).where(
            CrawlTask.id == task_id,
            CrawlTask.user_id == current_user.id
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Can only cancel pending or running tasks
    if task.status not in ["pending", "running"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel task with status: {task.status}"
        )
    
    task.status = "cancelled"
    await db.commit()
    
    return None


@router.get("/{task_id}/logs")
async def get_task_logs(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = await db.execute(
        select(CrawlTask).where(
            CrawlTask.id == task_id,
            CrawlTask.user_id == current_user.id
        )
    )
    task = result.scalar_one_or_none()
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # In a real app, you'd fetch logs from a logging service or file
    return {
        "task_id": task_id,
        "logs": "Log content would be retrieved from storage",
        "errors": task.errors
    }
