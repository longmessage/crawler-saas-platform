"""
Proxy Service - 代理管理服务
"""
from typing import List, Optional, Dict
import asyncio

from app.database.db import AsyncSessionLocal
from app.models import ProxyPool


class ProxyService:
    """代理服务"""
    
    def __init__(self):
        self.proxy_cache: Dict[int, List[str]] = {}
    
    async def get_proxy_pool(self, pool_id: int) -> Optional[ProxyPool]:
        """获取代理池"""
        async with AsyncSessionLocal() as db:
            from sqlalchemy import select
            result = await db.execute(
                select(ProxyPool).where(ProxyPool.id == pool_id)
            )
            return result.scalar_one_or_none()
    
    async def list_proxy_pools(self) -> List[ProxyPool]:
        """列出所有代理池"""
        async with AsyncSessionLocal() as db:
            from sqlalchemy import select
            result = await db.execute(
                select(ProxyPool).where(ProxyPool.is_active == True)
            )
            return result.scalars().all()
    
    async def create_proxy_pool(
        self,
        name: str,
        source_type: str,
        config: Dict
    ) -> ProxyPool:
        """创建代理池"""
        async with AsyncSessionLocal() as db:
            pool = ProxyPool(
                name=name,
                source_type=source_type,
                config=config,
                is_active=True
            )
            db.add(pool)
            await db.commit()
            await db.refresh(pool)
            return pool
    
    async def get_proxies(self, pool_id: int) -> List[str]:
        """获取代理列表"""
        if pool_id in self.proxy_cache:
            return self.proxy_cache[pool_id]
        
        pool = await self.get_proxy_pool(pool_id)
        if not pool:
            return []
        
        # 根据 source_type 获取代理
        if pool.source_type == "static":
            proxies = pool.config.get("proxies", [])
        elif pool.source_type == "smartproxy":
            proxies = [self._format_smartproxy(pool.config)]
        else:
            proxies = []
        
        self.proxy_cache[pool_id] = proxies
        return proxies
    
    def _format_smartproxy(self, config: Dict) -> str:
        """格式化 SmartProxy"""
        username = config.get("username", "")
        password = config.get("password", "")
        return f"http://{username}:{password}@gate.smartproxy.com:7000"
    
    async def refresh_pool(self, pool_id: int):
        """刷新代理池"""
        if pool_id in self.proxy_cache:
            del self.proxy_cache[pool_id]
        await self.get_proxies(pool_id)


# Singleton
proxy_service = ProxyService()
