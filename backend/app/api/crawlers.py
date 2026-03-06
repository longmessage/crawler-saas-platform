"""
API - Crawler Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List
from datetime import datetime

from app.database.db import get_db
from app.config.security import get_current_active_user
from app.models import User
from app.models import Crawler, Project
from app.schemas import (
    CrawlerCreate, CrawlerUpdate, CrawlerResponse, 
    CrawlerListResponse, SelectorSchema
)
from app.services.crawler_service import CrawlerService

router = APIRouter(prefix="/crawlers", tags=["Crawlers"])


@router.post("", response_model=CrawlerResponse, status_code=status.HTTP_201_CREATED)
async def create_crawler(
    crawler_data: CrawlerCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Verify project belongs to user
    result = await db.execute(
        select(Project).where(
            Project.id == crawler_data.project_id,
            Project.user_id == current_user.id
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Check quota
    result = await db.execute(
        select(func.count(Crawler.id)).where(Crawler.user_id == current_user.id)
    )
    crawler_count = result.scalar()
    
    if crawler_count >= current_user.quota_crawlers:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Quota exceeded. Maximum {current_user.quota_crawlers} crawlers allowed."
        )
    
    # Create crawler
    crawler_service = CrawlerService(db)
    crawler = await crawler_service.create_crawler(crawler_data, current_user.id)
    return crawler



@router.get("", response_model=CrawlerListResponse)
async def list_crawlers(
    project_id: int = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = select(Crawler).where(Crawler.user_id == current_user.id)
    
    if project_id:
        query = query.where(Crawler.project_id == project_id)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar()
    
    # Get paginated results
    query = query.order_by(Crawler.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    crawlers = result.scalars().all()
    
    return {
        "items": crawlers,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/{crawler_id}", response_model=CrawlerResponse)
async def get_crawler(
    crawler_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = await db.execute(
        select(Crawler).where(
            Crawler.id == crawler_id,
            Crawler.user_id == current_user.id
        )
    )
    crawler = result.scalar_one_or_none()
    
    if not crawler:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crawler not found"
        )
    
    return crawler


@router.patch("/{crawler_id}", response_model=CrawlerResponse)
async def update_crawler(
    crawler_id: int,
    crawler_data: CrawlerUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = await db.execute(
        select(Crawler).where(
            Crawler.id == crawler_id,
            Crawler.user_id == current_user.id
        )
    )
    crawler = result.scalar_one_or_none()
    
    if not crawler:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crawler not found"
        )
    
    # Update fields
    update_data = crawler_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(crawler, field, value)
    
    crawler.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(crawler)
    
    return crawler


@router.delete("/{crawler_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_crawler(
    crawler_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = await db.execute(
        select(Crawler).where(
            Crawler.id == crawler_id,
            Crawler.user_id == current_user.id
        )
    )
    crawler = result.scalar_one_or_none()
    
    if not crawler:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crawler not found"
        )
    
    await db.delete(crawler)
    await db.commit()
    
    return None


@router.post("/{crawler_id}/run", status_code=status.HTTP_202_ACCEPTED)
async def run_crawler(
    crawler_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Start a crawler task"""
    result = await db.execute(
        select(Crawler).where(
            Crawler.id == crawler_id,
            Crawler.user_id == current_user.id
        )
    )
    crawler = result.scalar_one_or_none()
    
    if not crawler:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crawler not found"
        )
    
    if not crawler.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Crawler is inactive"
        )
    
    # Create and queue task
    from app.workers.crawl_tasks import crawl_task
    task = crawl_task.delay(crawler_id, current_user.id)
    
    # Update crawler
    crawler.last_run = datetime.utcnow()
    crawler.total_runs += 1
    await db.commit()
    
    return {"task_id": task.id, "status": "queued"}


@router.post("/{crawler_id}/test", status_code=status.HTTP_200_OK)
async def test_crawler(
    crawler_id: int,
    test_url: str = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Test a crawler on a specific URL"""
    result = await db.execute(
        select(Crawler).where(
            Crawler.id == crawler_id,
            Crawler.user_id == current_user.id
        )
    )
    crawler = result.scalar_one_or_none()
    
    if not crawler:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Crawler not found"
        )
    
    # Run test (synchronous, limited)
    from app.services.crawler_service import CrawlerService
    crawler_service = CrawlerService(db)
    result_data = await crawler_service.test_crawler(crawler, test_url)
    
    return {"data": result_data, "count": len(result_data)}
