"""
News Spider - 新闻爬虫
"""
import scrapy
from typing import Iterator, Dict, Any
from datetime import datetime


class NewsSpider(scrapy.Spider):
    """新闻爬虫"""
    
    name = "news"
    
    def __init__(self, start_url: str = None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.start_urls = [start_url] if start_url else []
    
    def parse(self, response) -> Iterator[Dict[str, Any]]:
        """解析新闻页面"""
        
        # 提取文章列表
        articles = response.css("article, .article, .post, .news-item")
        
        for article in articles:
            item = {}
            
            # 标题
            item["title"] = article.css("h1::text, h2::text, h3::text, .title::text").get()
            item["title"] = item["title"].strip() if item["title"] else ""
            
            # 链接
            item["url"] = article.css("a::attr(href)").get()
            
            # 摘要
            item["summary"] = article.css(".summary::text, .description::text, .excerpt::text").get()
            item["summary"] = item["summary"].strip() if item["summary"] else ""
            
            # 图片
            item["image"] = article.css("img::attr(src)").get()
            
            # 发布时间
            item["published_at"] = article.css("time::attr(datetime), .date::text, .publish-date::text").get()
            
            # 作者
            item["author"] = article.css(".author::text, [itemprop='author']::text").get()
            
            if item.get("title"):
                yield item
    
    def parse_article(self, response) -> Iterator[Dict[str, Any]]:
        """解析单篇文章"""
        item = {}
        
        item["title"] = response.css("h1::text, [itemprop='headline']::text").get()
        item["content"] = " ".join(response.css("[itemprop='articleBody'] p::text, .article-content p::text").getall())
        item["author"] = response.css("[itemprop='author']::text, .author::text").get()
        item["published_at"] = response.css("time::attr(datetime), [itemprop='datePublished']::text").get()
        
        yield item
