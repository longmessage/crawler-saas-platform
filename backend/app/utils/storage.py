"""
Storage Utilities - S3/MinIO Integration
"""
import io
from typing import Optional
from minio import Minio
from minio.error import S3Error

from app.config.settings import settings


class StorageClient:
    def __init__(self):
        self.client = Minio(
            settings.S3_ENDPOINT,
            access_key=settings.S3_ACCESS_KEY,
            secret_key=settings.S3_SECRET_KEY,
            secure=settings.S3_SECURE
        )
        self.bucket = settings.S3_BUCKET
        self._ensure_bucket()
    
    def _ensure_bucket(self):
        """Create bucket if it doesn't exist"""
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
        except S3Error as e:
            print(f"Error creating bucket: {e}")
    
    async def upload_file(
        self,
        data: str | bytes,
        key: str,
        content_type: str = "application/json"
    ) -> str:
        """Upload file to S3"""
        try:
            if isinstance(data, str):
                data = data.encode('utf-8')
            
            data_io = io.BytesIO(data)
            data_size = len(data)
            
            self.client.put_object(
                self.bucket,
                key,
                data_io,
                data_size,
                content_type=content_type
            )
            
            return f"s3://{self.bucket}/{key}"
            
        except S3Error as e:
            print(f"Error uploading file: {e}")
            raise
    
    async def download_file(self, key: str) -> bytes:
        """Download file from S3"""
        try:
            response = self.client.get_object(self.bucket, key)
            data = response.read()
            response.close()
            response.release_conn()
            return data
            
        except S3Error as e:
            print(f"Error downloading file: {e}")
            raise
    
    async def delete_file(self, key: str):
        """Delete file from S3"""
        try:
            self.client.remove_object(self.bucket, key)
        except S3Error as e:
            print(f"Error deleting file: {e}")
            raise
    
    def get_presigned_url(self, key: str, expires_seconds: int = 3600) -> str:
        """Generate presigned URL for file access"""
        return self.client.presigned_get_object(self.bucket, key, expires_seconds)


# Singleton instance
_storage_client: Optional[StorageClient] = None


def get_storage_client() -> StorageClient:
    global _storage_client
    if _storage_client is None:
        _storage_client = StorageClient()
    return _storage_client


async def save_to_s3(data: str, bucket: str, key: str) -> str:
    """Convenience function to save data to S3"""
    client = get_storage_client()
    return await client.upload_file(data, key)
