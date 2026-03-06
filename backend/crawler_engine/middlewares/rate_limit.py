"""
Rate Limit Middleware - 速率限制中间件
"""
import time
from collections import defaultdict
from typing import Dict


class RateLimitMiddleware:
    """速率限制中间件"""
    
    def __init__(self, requests_per_second: float = 1.0):
        self.requests_per_second = requests_per_second
        self.last_request_time: Dict[str, float] = defaultdict(lambda: 0)
    
    @classmethod
    def from_crawler(cls, crawler):
        rps = crawler.settings.getfloat("RATE_LIMIT_RPS", 1.0)
        return cls(requests_per_second=rps)
    
    def process_request(self, request, spider):
        """处理请求 - 速率控制"""
        # 根据域名限制
        domain = request.url.split("/")[2] if "//" in request.url else "default"
        
        current_time = time.time()
        last_time = self.last_request_time[domain]
        
        # 计算最小间隔
        min_interval = 1.0 / self.requests_per_second
        
        # 如果请求太频繁，等待
        time_since_last = current_time - last_time
        if time_since_last < min_interval:
            wait_time = min_interval - time_since_last
            time.sleep(wait_time)
        
        # 更新最后请求时间
        self.last_request_time[domain] = time.time()
    
    def process_response(self, request, response, spider):
        """处理响应"""
        return response
    
    def process_exception(self, request, exception, spider):
        """处理异常"""
        return None
