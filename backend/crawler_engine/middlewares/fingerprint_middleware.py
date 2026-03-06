"""
Fingerprint Middleware - 指纹中间件
"""
from scrapy import signals


class FingerprintMiddleware:
    """浏览器指纹中间件"""
    
    def __init__(self):
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        ]
    
    @classmethod
    def from_crawler(cls, crawler):
        s = cls()
        crawler.signals.connect(s.spider_opened, signal=signals.spider_opened)
        return s
    
    def spider_opened(self, spider):
        spider.logger.info(f"Fingerprint middleware opened for {spider.name}")
    
    def process_request(self, request, spider):
        """处理请求 - 设置指纹"""
        import random
        
        # 设置随机 User-Agent
        user_agent = random.choice(self.user_agents)
        request.headers["User-Agent"] = user_agent
        
        # 设置常见请求头
        request.headers["Accept"] = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
        request.headers["Accept-Language"] = "en-US,en;q=0.9"
        request.headers["Accept-Encoding"] = "gzip, deflate"
        request.headers["Connection"] = "keep-alive"
        
        # 设置 Referer
        if not request.headers.get("Referer"):
            request.headers["Referer"] = "https://www.google.com/"
    
    def process_response(self, request, response, spider):
        """处理响应"""
        return response
    
    def process_exception(self, request, exception, spider):
        """处理异常"""
        return None
