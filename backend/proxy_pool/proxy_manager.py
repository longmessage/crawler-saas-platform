"""
Proxy Pool - 代理池管理
支持多种代理源：静态、旋转、智能代理
"""
import random
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import httpx

from app.config.settings import settings


class ProxyPool:
    """代理池管理器"""
    
    def __init__(self, pool_config: Dict = None):
        self.proxies: List[Dict] = []
        self.pool_config = pool_config or {}
        self.source_type = pool_config.get("source_type", "static") if pool_config else "static"
        self._last_refresh = None
        self._refresh_interval = 300  # 5 minutes
    
    async def initialize(self):
        """初始化代理池"""
        await self.refresh()
    
    async def refresh(self):
        """刷新代理列表"""
        if self.source_type == "static":
            await self._load_static_proxies()
        elif self.source_type == "rotating":
            await self._load_rotating_proxies()
        elif self.source_type == "smartproxy":
            await self._load_smartproxy()
        elif self.source_type == "luminati":
            await self._load_luminati()
        
        self._last_refresh = datetime.utcnow()
    
    async def _load_static_proxies(self):
        """加载静态代理列表"""
        # 从配置或数据库加载
        static_proxies = self.pool_config.get("proxies", [
            # 示例格式: "http://user:pass@host:port"
        ])
        
        self.proxies = [
            {
                "url": p,
                "status": "active",
                "last_check": datetime.utcnow(),
                "success_count": 0,
                "fail_count": 0,
            }
            for p in static_proxies
        ]
    
    async def _load_rotating_proxies(self):
        """加载旋转代理"""
        # 从代理供应商 API 获取
        api_key = self.pool_config.get("api_key")
        if not api_key:
            return
        
        # 示例实现
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.proxies.io/list?key={api_key}&count=100"
                )
                if response.status_code == 200:
                    data = response.json()
                    self.proxies = [
                        {
                            "url": f"http://{p['ip']}:{p['port']}",
                            "status": "active",
                            "last_check": datetime.utcnow(),
                            "success_count": 0,
                            "fail_count": 0,
                        }
                        for p in data.get("proxies", [])
                    ]
        except Exception as e:
            print(f"Failed to load rotating proxies: {e}")
    
    async def _load_smartproxy(self):
        """加载 SmartProxy"""
        username = self.pool_config.get("username")
        password = self.pool_config.get("password")
        zone = self.pool_config.get("zone", "datacenter")
        
        # 创建一个代理端点
        if username and password:
            self.proxies = [{
                "url": f"http://{username}-country-us:{password}@gate.smartproxy.com:7000",
                "status": "active",
                "last_check": datetime.utcnow(),
                "success_count": 0,
                "fail_count": 0,
            }]
    
    async def _load_luminati(self):
        """加载 Luminati 代理"""
        # 类似 SmartProxy
        pass
    
    def get_proxy(self) -> Optional[str]:
        """获取一个可用代理"""
        if not self.proxies:
            return None
        
        # 过滤活跃代理
        active = [p for p in self.proxies if p["status"] == "active"]
        if not active:
            return None
        
        # 加权随机选择（成功率高的优先）
        weights = []
        for p in active:
            total = p["success_count"] + p["fail_count"] + 1
            weight = p["success_count"] / total
            weights.append(weight)
        
        selected = random.choices(active, weights=weights, k=1)[0]
        return selected["url"]
    
    async def validate_proxy(self, proxy_url: str) -> bool:
        """验证代理是否可用"""
        try:
            async with httpx.AsyncClient(
                proxies={"http": proxy_url, "https": proxy_url},
                timeout=10.0
            ) as client:
                response = await client.get("http://httpbin.org/ip")
                return response.status_code == 200
        except:
            return False
    
    def report_result(self, proxy_url: str, success: bool):
        """报告代理使用结果"""
        for p in self.proxies:
            if p["url"] == proxy_url:
                if success:
                    p["success_count"] += 1
                else:
                    p["fail_count"] += 1
                
                # 失败次数过多则标记为 inactive
                if p["fail_count"] > 10:
                    p["status"] = "inactive"
                break
    
    def get_stats(self) -> Dict:
        """获取代理池统计"""
        total = len(self.proxies)
        active = len([p for p in self.proxies if p["status"] == "active"])
        
        total_success = sum(p["success_count"] for p in self.proxies)
        total_fail = sum(p["fail_count"] for p in self.proxies)
        
        return {
            "total_proxies": total,
            "active_proxies": active,
            "success_rate": total_success / (total_success + total_fail) if (total_success + total_fail) > 0 else 0,
            "last_refresh": self._last_refresh,
        }


class ProxyMiddleware:
    """Scrapy 代理中间件"""
    
    def __init__(self, pool: ProxyPool):
        self.pool = pool
    
    @classmethod
    def from_crawler(cls, crawler):
        pool = ProxyPool()
        return cls(pool)
    
    def process_request(self, request, spider):
        proxy = self.pool.get_proxy()
        if proxy:
            request.meta["proxy"] = proxy
    
    def process_response(self, request, response, spider):
        # 检查响应状态
        if response.status >= 400:
            proxy = request.meta.get("proxy")
            if proxy:
                self.pool.report_result(proxy, False)
        else:
            proxy = request.meta.get("proxy")
            if proxy:
                self.pool.report_result(proxy, True)
        
        return response
    
    def process_exception(self, request, exception, spider):
        proxy = request.meta.get("proxy")
        if proxy:
            self.pool.report_result(proxy, False)
        
        return None
