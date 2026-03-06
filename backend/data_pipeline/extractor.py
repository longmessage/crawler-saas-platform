"""
Extractor - 数据提取
"""
from typing import Any, Dict, List, Optional
from bs4 import BeautifulSoup
import re


class DataExtractor:
    """数据提取器"""
    
    @staticmethod
    def extract_from_html(html: str, selectors: Dict[str, str]) -> Dict[str, Any]:
        """从 HTML 提取数据"""
        soup = BeautifulSoup(html, "lxml")
        result = {}
        
        for field_name, selector in selectors.items():
            if selector.startswith("//"):
                # XPath
                elements = soup.select(selector)
            else:
                # CSS
                elements = soup.select(selector)
            
            if not elements:
                result[field_name] = None
            elif len(elements) == 1:
                result[field_name] = elements[0].get_text(strip=True)
            else:
                result[field_name] = [e.get_text(strip=True) for e in elements]
        
        return result
    
    @staticmethod
    def extract_json(json_data: Dict, path: str, default: Any = None) -> Any:
        """从 JSON 提取数据"""
        keys = path.split(".")
        current = json_data
        
        for key in keys:
            if isinstance(current, dict):
                current = current.get(key)
            elif isinstance(current, list):
                try:
                    current = current[int(key)]
                except (ValueError, IndexError):
                    return default
            else:
                return default
            
            if current is None:
                return default
        
        return current
    
    @staticmethod
    def extract_table(html: str) -> List[Dict[str, str]]:
        """从 HTML 提取表格"""
        soup = BeautifulSoup(html, "lxml")
        table = soup.find("table")
        
        if not table:
            return []
        
        # 获取表头
        headers = []
        for th in table.find_all("th"):
            headers.append(th.get_text(strip=True))
        
        # 提取行数据
        rows = []
        for tr in table.find_all("tr")[1:]:  # 跳过表头
            cells = tr.find_all("td")
            if len(cells) == len(headers):
                row = {headers[i]: cells[i].get_text(strip=True) for i in range(len(headers))}
                rows.append(row)
        
        return rows


# Singleton
extractor = DataExtractor()
