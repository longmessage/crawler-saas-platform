"""
E-commerce Spider - 电商爬虫
"""
import scrapy
from typing import Iterator, Dict, Any


class EcommerceSpider(scrapy.Spider):
    """电商爬虫"""
    
    name = "ecommerce"
    
    # 常见电商选择器
    PRODUCT_SELECTORS = {
        "title": {
            "css": [".product-title", ".product-name", "h1.title", "[itemprop='name']"],
            "xpath": ["//h1/text()", "//div[@class='name']/text()"]
        },
        "price": {
            "css": [".price", ".product-price", "[itemprop='price']", ".sale-price"],
            "xpath": ["//span[@class='price']/text()", "//div[@itemprop='price']/text()"]
        },
        "image": {
            "css": [".product-image img", "[itemprop='image']", ".gallery img"],
            "xpath": ["//img[@class='product']/@src", "//div[@class='image']//img/@src"]
        },
        "description": {
            "css": [".product-description", "[itemprop='description']", ".desc"],
            "xpath": ["//div[@itemprop='description']//text()"]
        }
    }
    
    def __init__(self, start_url: str = None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.start_urls = [start_url] if start_url else []
    
    def parse(self, response) -> Iterator[Dict[str, Any]]:
        """解析商品页面"""
        item = {}
        
        # 提取标题
        item["title"] = self._extract_first(response, self.PRODUCT_SELECTORS["title"])
        
        # 提取价格
        item["price"] = self._extract_first(response, self.PRODUCT_SELECTORS["price"])
        
        # 提取图片
        item["image"] = self._extract_first(response, self.PRODUCT_SELECTORS["image"], attribute="src")
        
        # 提取描述
        item["description"] = self._extract_first(response, self.PRODUCT_SELECTORS["description"])
        
        # 提取评分
        item["rating"] = response.css("[itemprop='ratingValue']::attr(content)").get()
        
        # 提取评论数
        item["reviews_count"] = response.css("[itemprop='reviewCount']::text").get()
        
        yield item
    
    def _extract_first(self, response, selectors: Dict, attribute: str = None) -> str:
        """提取第一个匹配的元素"""
        # 尝试 CSS 选择器
        for css in selectors.get("css", []):
            if attribute:
                elem = response.css(f"{css}::attr({attribute})").get()
            else:
                elem = response.css(f"{css}::text").get()
            
            if elem:
                return elem.strip()
        
        # 尝试 XPath
        for xpath in selectors.get("xpath", []):
            elem = response.xpath(xpath).get()
            if elem:
                return elem.strip()
        
        return ""
