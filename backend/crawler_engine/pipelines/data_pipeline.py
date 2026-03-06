"""
Data Pipeline - 数据处理管道
"""
from typing import Any, Dict, List


class DataPipeline:
    """数据处理管道"""
    
    def __init__(self):
        self.items: List[Dict] = []
    
    def process_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """处理单个数据项"""
        # 清理空值
        item = {k: v for k, v in item.items() if v}
        
        # 去除空白
        for key, value in item.items():
            if isinstance(value, str):
                item[key] = value.strip()
        
        return item
    
    def open_spider(self, spider):
        """爬虫开启时"""
        self.items = []
    
    def close_spider(self, spider):
        """爬虫关闭时"""
        pass
    
    def get_items(self) -> List[Dict]:
        """获取所有数据项"""
        return self.items
