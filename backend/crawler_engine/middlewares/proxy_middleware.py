"""
Proxy Middleware - 代理中间件
"""
import random
from typing import Optional


class ProxyMiddleware:
    """Scrapy 代理中间件"""
    
    def __init__(self, proxies: list = None):
        self.proxies = proxies or []
    
    @classmethod
    def from_crawler(cls, crawler):
        # 从设置中获取代理列表
        proxies = crawler.settings.getlist("PROXIES")
        return cls(proxies)
    
    def process_request(self, request, spider):
        """处理请求"""
        if not self.proxies:
            return
        
        # 随机选择代理
        proxy = random.choice(self.proxies)
        request.meta["proxy"] = proxy
    
    def process_response(self, request, response, spider):
        """处理响应"""
        return response
    
    def process_exception(self, request, exception, spider):
        """处理异常"""
        # 代理失败时重试
        if request.meta.get("proxy"):
            spider.logger.error(f"Proxy failed: {request.meta['proxy']}")
        
        return None
