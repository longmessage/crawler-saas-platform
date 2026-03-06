"""
Parser - 数据解析工具
"""
from typing import Any, Dict, List, Optional
from bs4 import BeautifulSoup
from lxml import etree
import json
import re


class DataParser:
    """数据解析器"""
    
    @staticmethod
    def parse_html(html: str) -> BeautifulSoup:
        """解析 HTML"""
        return BeautifulSoup(html, 'lxml')
    
    @staticmethod
    def parse_json(text: str) -> Dict:
        """解析 JSON"""
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {}
    
    @staticmethod
    def extract_text(element, selector: str, default: str = "") -> str:
        """提取文本"""
        if element is None:
            return default
        
        found = element.select_one(selector) if hasattr(element, 'select_one') else None
        
        if found:
            return found.get_text(strip=True)
        return default
    
    @staticmethod
    def extract_attribute(element, selector: str, attr: str, default: str = "") -> str:
        """提取属性"""
        if element is None:
            return default
        
        found = element.select_one(selector) if hasattr(element, 'select_one') else None
        
        if found and found.get(attr):
            return found[attr]
        return default
    
    @staticmethod
    def extract_all(element, selector: str) -> List:
        """提取所有元素"""
        if element is None:
            return []
        
        return element.select(selector) if hasattr(element, 'select') else []
    
    @staticmethod
    def clean_text(text: str) -> str:
        """清理文本"""
        if not text:
            return ""
        
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)
        # 移除特殊字符
        text = text.strip()
        
        return text
    
    @staticmethod
    def extract_numbers(text: str) -> List[float]:
        """提取数字"""
        if not text:
            return []
        
        pattern = r'-?\d+\.?\d*'
        matches = re.findall(pattern, text)
        
        return [float(m) for m in matches]
    
    @staticmethod
    def extract_price(text: str) -> Optional[float]:
        """提取价格"""
        numbers = DataParser.extract_numbers(text)
        return numbers[0] if numbers else None


# Singleton
parser = DataParser()
