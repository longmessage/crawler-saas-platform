"""
Elastic Indexer - Elasticsearch 索引
"""
from typing import Dict, List, Any, Optional
from datetime import datetime

from app.config.settings import settings


class ElasticIndexer:
    """Elasticsearch 索引器"""
    
    def __init__(self):
        self.client = None
        self.index_name = settings.ELASTICSEARCH_INDEX
    
    def _get_client(self):
        """获取 Elasticsearch 客户端"""
        if self.client is None:
            try:
                from elasticsearch import Elasticsearch
                self.client = Elasticsearch([settings.ELASTICSEARCH_URL])
            except Exception as e:
                print(f"Failed to connect to Elasticsearch: {e}")
                return None
        
        return self.client
    
    def create_index(self, mappings: Dict = None):
        """创建索引"""
        client = self._get_client()
        if not client:
            return False
        
        if mappings is None:
            mappings = {
                "mappings": {
                    "properties": {
                        "title": {"type": "text"},
                        "content": {"type": "text"},
                        "url": {"type": "keyword"},
                        "crawled_at": {"type": "date"}
                    }
                }
            }
        
        try:
            if not client.indices.exists(index=self.index_name):
                client.indices.create(index=self.index_name, body=mappings)
            return True
        except Exception as e:
            print(f"Failed to create index: {e}")
            return False
    
    def index_document(self, doc_id: str, document: Dict[str, Any]) -> bool:
        """索引单个文档"""
        client = self._get_client()
        if not client:
            return False
        
        try:
            document["indexed_at"] = datetime.utcnow().isoformat()
            client.index(index=self.index_name, id=doc_id, body=document)
            return True
        except Exception as e:
            print(f"Failed to index document: {e}")
            return False
    
    def bulk_index(self, documents: List[Dict[str, Any]]) -> int:
        """批量索引文档"""
        client = self._get_client()
        if not client:
            return 0
        
        from elasticsearch.helpers import bulk
        
        actions = []
        for i, doc in enumerate(documents):
            action = {
                "_index": self.index_name,
                "_id": str(i),
                "_source": doc
            }
            actions.append(action)
        
        try:
            success, failed = bulk(client, actions)
            return success
        except Exception as e:
            print(f"Failed to bulk index: {e}")
            return 0
    
    def search(self, query: str, size: int = 10) -> List[Dict]:
        """搜索文档"""
        client = self._get_client()
        if not client:
            return []
        
        try:
            result = client.search(
                index=self.index_name,
                body={
                    "query": {"match": {"content": query}},
                    "size": size
                }
            )
            
            return [hit["_source"] for hit in result["hits"]["hits"]]
        except Exception as e:
            print(f"Search failed: {e}")
            return []


# Singleton
elastic_indexer = ElasticIndexer()
