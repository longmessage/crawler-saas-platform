"""
API - AI Crawler Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.database.db import get_db
from app.config.security import get_current_active_user
from app.models import User
from app.models import Crawler, Project
from app.schemas import AICrawlerRequest, AICrawlerResponse, CrawlerResponse
from ai_crawler.generator import generate_crawler_ai

router = APIRouter(prefix="/ai", tags=["AI Crawler"])


@router.post("/generate", response_model=AICrawlerResponse)
async def generate_crawler_with_ai(
    request: AICrawlerRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    AI 自动生成爬虫
    用户提供 URL + 描述，AI 自动分析页面结构并生成选择器
    """
    try:
        # 调用 AI 生成爬虫配置
        config = await generate_crawler_ai(
            url=request.url,
            description=request.description,
            fields=request.sample_fields
        )
        
        return AICrawlerResponse(
            crawler=None,  # 还没创建
            selectors=config.get("selectors", []),
            confidence=0.85  # 简化处理
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI generation failed: {str(e)}"
        )


@router.post("/generate-and-create", response_model=CrawlerResponse)
async def generate_and_create_crawler(
    request: AICrawlerRequest,
    project_id: int,
    crawler_name: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    AI 自动生成并创建爬虫
    """
    # 验证项目
    result = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.user_id == current_user.id
        )
    )
    project = result.scalar_one_or_none()
    
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    try:
        # AI 生成配置
        config = await generate_crawler_ai(
            url=request.url,
            description=request.description,
            fields=request.sample_fields
        )
        
        # 创建爬虫
        crawler = Crawler(
            project_id=project_id,
            user_id=current_user.id,
            name=crawler_name,
            description=request.description,
            crawler_type=config.get("crawler_type", "generic"),
            start_url=config["start_url"],
            allowed_domains=config.get("allowed_domains", []),
            selectors=config.get("selectors", []),
            selector_type="css",
            max_pages=10,
            render_javascript=False,
            ai_generated=True,
            ai_prompt=request.description
        )
        
        db.add(crawler)
        await db.commit()
        await db.refresh(crawler)
        
        return crawler
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create AI crawler: {str(e)}"
        )


@router.post("/preview")
async def preview_selectors(
    url: str,
    description: str,
    current_user: User = Depends(get_current_active_user)
):
    """
    预览 AI 生成的选择器（不保存）
    """
    try:
        config = await generate_crawler_ai(
            url=url,
            description=description
        )
        
        return {
            "selectors": config.get("selectors", []),
            "crawler_type": config.get("crawler_type"),
            "confidence": 0.85
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
