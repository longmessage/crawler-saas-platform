"""
AI Crawler - 自动从 URL 生成爬虫
基于 LLM 分析 HTML 结构，自动识别字段和选择器
"""
import re
from typing import List, Dict, Any, Optional

try:
    from openai import AsyncOpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

from bs4 import BeautifulSoup
import httpx

from app.config.settings import settings


class AICrawlerGenerator:
    """AI 驱动的爬虫自动生成器"""
    
    def __init__(self):
        if HAS_OPENAI:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY if hasattr(settings, 'OPENAI_API_KEY') else None)
        else:
            self.client = None
    
    async def generate_crawler(
        self,
        url: str,
        description: str,
        sample_fields: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        从 URL 和描述自动生成爬虫配置
        
        Args:
            url: 目标 URL
            description: 要提取什么数据（如 "商品名称、价格、评论"）
            sample_fields: 期望的字段列表
        
        Returns:
            爬虫配置字典
        """
        # 1. 获取页面 HTML
        html = await self._fetch_html(url)
        
        # 2. 简化 HTML（去除脚本、样式）
        simplified_html = self._simplify_html(html)
        
        # 3. 用 LLM 分析结构
        selectors = await self._analyze_with_llm(simplified_html, description, sample_fields)
        
        # 4. 返回爬虫配置
        return {
            "start_url": url,
            "selectors": selectors,
            "crawler_type": self._detect_crawler_type(url, description),
            "allowed_domains": [self._extract_domain(url)],
        }
    
    async def _fetch_html(self, url: str) -> str:
        """获取页面 HTML"""
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.text
    
    def _simplify_html(self, html: str) -> str:
        """简化 HTML，保留结构但去除干扰"""
        soup = BeautifulSoup(html, 'lxml')
        
        # 移除脚本、样式、注释
        for tag in soup(['script', 'style', 'noscript', 'iframe', 'svg']):
            tag.decompose()
        
        # 移除 class、id 之外的所有属性（保留结构）
        for tag in soup.find_all(True):
            attrs_to_keep = ['href', 'src', 'alt', 'title']
            attrs = dict(tag.attrs)
            for attr in attrs:
                if attr not in attrs_to_keep:
                    del tag.attrs[attr]
        
        # 限制长度
        html_str = str(soup)
        if len(html_str) > 50000:
            html_str = html_str[:50000] + "..."
        
        return html_str
    
    async def _analyze_with_llm(
        self,
        html: str,
        description: str,
        sample_fields: Optional[List[str]] = None
    ) -> List[Dict[str, str]]:
        """使用 LLM 分析 HTML 并生成选择器"""
        
        # 构建提示词
        prompt = f"""你是一个专业的网页爬虫工程师。请分析以下 HTML 结构，生成用于数据提取的 CSS 选择器。

目标描述：{description}
期望字段：{sample_fields or '根据描述自动推断'}

HTML 结构（简化后）：
{html}

请返回 JSON 格式的选择器配置：
```json
[
  {{
    "field_name": "字段名",
    "selector": "CSS 选择器",
    "attribute": "text|href|src|alt",
    "multiple": false
  }}
]
```

要求：
1. 选择器要精确、简洁
2. 优先使用 class、id、tag 选择器
3. 考虑列表页和详情页的不同
4. attribute 默认为 "text"，链接用 "href"，图片用 "src"
5. 如果是多条数据，multiple 设为 true

请直接返回 JSON，不要其他内容："""

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "你是一个专业的网页爬虫工程师，擅长分析 HTML 结构并生成精确的 CSS 选择器。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000,
            )
            
            # 解析 JSON 响应
            content = response.choices[0].message.content
            
            # 提取 JSON
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                import json
                selectors = json.loads(json_match.group())
                return selectors
            
            return []
            
        except Exception as e:
            print(f"LLM 分析失败: {e}")
            return self._fallback_selectors(description)
    
    def _fallback_selectors(self, description: str) -> List[Dict[str, str]]:
        """当 LLM 失败时的备用选择器"""
        # 简单的关键词匹配
        fields = []
        
        desc_lower = description.lower()
        
        if any(w in desc_lower for w in ['商品', '产品', 'product', 'item']):
            fields.extend([
                {"field_name": "title", "selector": ".title, h1, .product-title", "attribute": "text", "multiple": False},
                {"field_name": "price", "selector": ".price, .product-price, [class*='price']", "attribute": "text", "multiple": False},
                {"field_name": "image", "selector": "img.product-image, .product img", "attribute": "src", "multiple": False},
            ])
        
        if any(w in desc_lower for w in ['新闻', 'news', '文章', 'article']):
            fields.extend([
                {"field_name": "title", "selector": "h1, .title, .news-title", "attribute": "text", "multiple": False},
                {"field_name": "content", "selector": ".content, .article-content, p", "attribute": "text", "multiple": True},
                {"field_name": "date", "selector": ".date, .publish-date, time", "attribute": "text", "multiple": False},
            ])
        
        return fields if fields else [
            {"field_name": "title", "selector": "h1, .title", "attribute": "text", "multiple": False},
            {"field_name": "link", "selector": "a", "attribute": "href", "multiple": True},
        ]
    
    def _detect_crawler_type(self, url: str, description: str) -> str:
        """检测爬虫类型"""
        text = (url + " " + description).lower()
        
        if any(w in text for w in ['amazon', 'taobao', 'jd', 'shop', 'store', 'product', '商品', 'shop']):
            return "ecommerce"
        elif any(w in text for w in ['news', '新闻', 'article', '文章', 'blog']):
            return "news"
        elif any(w in text for w in ['twitter', 'facebook', 'social', '微博', '社交']):
            return "social"
        else:
            return "generic"
    
    def _extract_domain(self, url: str) -> str:
        """提取域名"""
        match = re.search(r'https?://([^/]+)', url)
        return match.group(1) if match else ""


# 便捷函数
async def generate_crawler_ai(url: str, description: str, fields: List[str] = None) -> Dict[str, Any]:
    """自动生成爬虫配置的便捷函数"""
    generator = AICrawlerGenerator()
    return await generator.generate_crawler(url, description, fields)
