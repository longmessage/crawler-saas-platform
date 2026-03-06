"""
Cleaner - 数据清洗
"""
from typing import Dict, List, Any
import re


class DataCleaner:
    """数据清洗器"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """清洗文本"""
        if not text:
            return ""
        
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符
        text = text.replace('\u200b', '')  # 零宽空格
        text = text.replace('\xa0', ' ')   # 不间断空格
        
        return text.strip()
    
    @staticmethod
    def clean_price(price: str) -> float:
        """清洗价格"""
        if not price:
            return 0.0
        
        # 提取数字
        numbers = re.findall(r'[\d,]+\.?\d*', price.replace(',', ''))
        
        if numbers:
            return float(numbers[0])
        
        return 0.0
    
    @staticmethod
    def clean_url(url: str) -> str:
        """清洗 URL"""
        if not url:
            return ""
        
        # 移除空白字符
        url = url.strip()
        
        # 补全相对 URL
        if url.startswith("//"):
            url = "https:" + url
        elif url.startswith("/"):
            url = "https://example.com" + url
        
        return url
    
    @staticmethod
    def clean_dict(data: Dict[str, Any]) -> Dict[str, Any]:
        """清洗整个字典"""
        cleaned = {}
        
        for key, value in data.items():
            if isinstance(value, str):
                cleaned[key] = DataCleaner.clean_text(value)
            elif isinstance(value, dict):
                cleaned[key] = DataCleaner.clean_dict(value)
            elif isinstance(value, list):
                cleaned[key] = [DataCleaner.clean_text(v) if isinstance(v, str) else v for v in value]
            else:
                cleaned[key] = value
        
        return cleaned


# Singleton
cleaner = DataCleaner()
