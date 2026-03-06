"""
Storage Pipeline - 存储管道
"""
from typing import Any, Dict, List
import json
from datetime import datetime


class StoragePipeline:
    """存储管道 - 将数据保存到文件或数据库"""
    
    def __init__(self, storage_type: str = "file"):
        self.storage_type = storage_type
        self.items: List[Dict] = []
        self.filename = None
    
    @classmethod
    def from_crawler(cls, crawler):
        storage = crawler.settings.get("STORAGE_TYPE", "file")
        return cls(storage_type=storage)
    
    def open_spider(self, spider):
        """爬虫开启时"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.filename = f"{spider.name}_{timestamp}.json"
        self.items = []
    
    def process_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """处理数据项"""
        # 添加时间戳
        item["crawled_at"] = datetime.utcnow().isoformat()
        item["spider"] = getattr(spider, "name", "unknown")
        
        self.items.append(item)
        return item
    
    def close_spider(self, spider):
        """爬虫关闭时 - 保存数据"""
        if self.items:
            # 保存到文件
            try:
                with open(self.filename, "w", encoding="utf-8") as f:
                    json.dump(self.items, f, ensure_ascii=False, indent=2)
                spider.logger.info(f"Saved {len(self.items)} items to {self.filename}")
            except Exception as e:
                spider.logger.error(f"Failed to save items: {e}")
    
    def get_items(self) -> List[Dict]:
        """获取所有数据项"""
        return self.items
