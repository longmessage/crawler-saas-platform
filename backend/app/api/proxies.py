"""
API - Proxy Pool Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.database.db import get_db
from app.config.security import get_current_active_user
from app.models import User
from app.models import ProxyPool as ProxyPoolModel
from proxy_pool.proxy_manager import ProxyPool

router = APIRouter(prefix="/proxy-pools", tags=["Proxy Pools"])


# In-memory proxy pools (in production, use Redis)
_proxy_pools: dict[int, ProxyPool] = {}


@router.get("")
async def list_proxy_pools(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """列出用户的代理池"""
    result = await db.execute(
        select(ProxyPoolModel).where(ProxyPoolModel.is_active == True)
    )
    pools = result.scalars().all()
    
    return [
        {
            "id": p.id,
            "name": p.name,
            "source_type": p.source_type,
            "total_proxies": p.total_proxies,
            "active_proxies": p.active_proxies,
            "success_rate": p.success_rate,
        }
        for p in pools
    ]


@router.get("/{pool_id}/stats")
async def get_pool_stats(
    pool_id: int,
    current_user: User = Depends(get_current_active_user)
):
    """获取代理池统计"""
    if pool_id not in _proxy_pools:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proxy pool not found"
        )
    
    pool = _proxy_pools[pool_id]
    return pool.get_stats()


@router.post("/{pool_id}/refresh")
async def refresh_proxy_pool(
    pool_id: int,
    current_user: User = Depends(get_current_active_user)
):
    """刷新代理池"""
    if pool_id not in _proxy_pools:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proxy pool not found"
        )
    
    pool = _proxy_pools[pool_id]
    await pool.refresh()
    
    return {"status": "refreshed", "proxies_count": len(pool.proxies)}


@router.get("/{pool_id}/proxy")
async def get_proxy(
    pool_id: int,
    current_user: User = Depends(get_current_active_user)
):
    """获取一个可用代理"""
    if pool_id not in _proxy_pools:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proxy pool not found"
        )
    
    pool = _proxy_pools[pool_id]
    proxy = pool.get_proxy()
    
    if not proxy:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No available proxies"
        )
    
    return {"proxy": proxy}


@router.post("/{pool_id}/report")
async def report_proxy_result(
    pool_id: int,
    proxy: str,
    success: bool,
    current_user: User = Depends(get_current_active_user)
):
    """报告代理使用结果"""
    if pool_id not in _proxy_pools:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Proxy pool not found"
        )
    
    pool = _proxy_pools[pool_id]
    pool.report_result(proxy, success)
    
    return {"status": "reported"}
