"""
Deduplicate - 数据去重工具
"""
import hashlib
from typing import Any, Dict, List, Set
from datetime import datetime


class Deduplicator:
    """数据去重器"""
    
    def __init__(self):
        self.seen_hashes: Set[str] = set()
    
    def generate_hash(self, data: Dict[str, Any], fields: List[str] = None) -> str:
        """生成数据指纹"""
        if fields is None:
            # 使用所有字段
            key_values = sorted(data.items())
        else:
            # 只使用指定字段
            key_values = [(k, data.get(k)) for k in fields if k in data]
            key_values = sorted(key_values)
        
        # 转换为字符串
        key_str = str(key_values)
        
        # 生成 MD5 哈希
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def is_duplicate(self, data: Dict[str, Any], fields: List[str] = None) -> bool:
        """检查是否重复"""
        hash_value = self.generate_hash(data, fields)
        
        if hash_value in self.seen_hashes:
            return True
        
        self.seen_hashes.add(hash_value)
        return False
    
    def deduplicate(self, items: List[Dict[str, Any]], fields: List[str] = None) -> List[Dict[str, Any]]:
        """批量去重"""
        unique_items = []
        
        for item in items:
            if not self.is_duplicate(item, fields):
                unique_items.append(item)
        
        return unique_items
    
    def clear(self):
        """清除缓存"""
        self.seen_hashes.clear()
    
    @property
    def count(self) -> int:
        """已缓存数量"""
        return len(self.seen_hashes)


# Singleton
deduplicator = Deduplicator()
