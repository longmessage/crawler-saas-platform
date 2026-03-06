"""
API - API Keys Routes
"""
import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.database.db import get_db
from app.config.security import get_current_active_user
from app.models import User

router = APIRouter(prefix="/api-keys", tags=["API Keys"])


@router.get("")
async def list_api_keys(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """列出用户的 API Keys"""
    result = await db.execute(
        select(APIKey).where(APIKey.user_id == current_user.id)
    )
    keys = result.scalars().all()
    
    return {
        "items": [
            {
                "id": k.id,
                "name": k.name,
                "key": k.key[:20] + "...",
                "full_key": k.key if k.last_used is None else None,  # Only show full key once
                "rate_limit": k.rate_limit,
                "is_active": k.is_active,
                "last_used": k.last_used,
                "created_at": k.created_at.isoformat() if k.created_at else None
            }
            for k in keys
        ],
        "total": len(keys)
    }


@router.post("")
async def create_api_key(
    name: str = "My API Key",
    rate_limit: int = 60,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """创建新的 API Key"""
    # 生成随机 key
    key = "csk_" + secrets.token_urlsafe(32)
    
    api_key = APIKey(
        user_id=current_user.id,
        key=key,
        name=name,
        rate_limit=rate_limit,
        is_active=True
    )
    
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)
    
    return {
        "id": api_key.id,
        "name": api_key.name,
        "key": api_key.key,  # 首次返回完整 key
        "rate_limit": api_key.rate_limit,
        "is_active": api_key.is_active,
        "created_at": api_key.created_at.isoformat() if api_key.created_at else None
    }


@router.delete("/{key_id}")
async def delete_api_key(
    key_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """删除 API Key"""
    result = await db.execute(
        select(APIKey).where(
            APIKey.id == key_id,
            APIKey.user_id == current_user.id
        )
    )
    key = result.scalar_one_or_none()
    
    if not key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API Key not found"
        )
    
    await db.delete(key)
    await db.commit()
    
    return {"status": "deleted"}


# Import APIKey model
from app.models import APIKey
