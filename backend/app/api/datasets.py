"""
API - Dataset Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional

from app.database.db import get_db
from app.config.security import get_current_active_user
from app.models import User
from app.models import Dataset, Crawler
from app.schemas import DatasetResponse, DatasetListResponse, DatasetDataResponse
from app.utils.storage import get_storage_client

router = APIRouter(prefix="/datasets", tags=["Datasets"])


@router.get("", response_model=DatasetListResponse)
async def list_datasets(
    crawler_id: int = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """列出用户的数据集"""
    query = select(Dataset).where(Dataset.user_id == current_user.id)
    
    if crawler_id:
        query = query.where(Dataset.crawler_id == crawler_id)
    
    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar()
    
    # Get paginated results
    query = query.order_by(Dataset.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    datasets = result.scalars().all()
    
    return {
        "items": datasets,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/{dataset_id}", response_model=DatasetResponse)
async def get_dataset(
    dataset_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取数据集详情"""
    result = await db.execute(
        select(Dataset).where(
            Dataset.id == dataset_id,
            Dataset.user_id == current_user.id
        )
    )
    dataset = result.scalar_one_or_none()
    
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    # Get crawler name
    crawler_result = await db.execute(
        select(Crawler).where(Crawler.id == dataset.crawler_id)
    )
    crawler = crawler_result.scalar_one_or_none()
    
    response = DatasetResponse(
        id=dataset.id,
        crawler_id=dataset.crawler_id,
        task_id=dataset.task_id,
        user_id=dataset.user_id,
        name=dataset.name,
        description=dataset.description,
        storage_type=dataset.storage_type,
        storage_path=dataset.storage_path,
        file_size_mb=dataset.file_size_mb,
        row_count=dataset.row_count,
        format=dataset.format,
        is_processed=dataset.is_processed,
        is_indexed=dataset.is_indexed,
        created_at=dataset.created_at
    )
    
    return response


@router.get("/{dataset_id}/data")
async def get_dataset_data(
    dataset_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取数据集内容"""
    result = await db.execute(
        select(Dataset).where(
            Dataset.id == dataset_id,
            Dataset.user_id == current_user.id
        )
    )
    dataset = result.scalar_one_or_none()
    
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    try:
        # 从存储获取数据
        storage = get_storage_client()
        
        if dataset.storage_type == "s3" and dataset.storage_path:
            # 从 S3 下载
            key = dataset.storage_path.replace(f"s3://{storage.bucket}/", "")
            data = await storage.download_file(key)
            
            import json
            all_data = json.loads(data.decode('utf-8'))
            
            # 分页
            start = (page - 1) * page_size
            end = start + page_size
            page_data = all_data[start:end]
            
            return {
                "data": page_data,
                "total": len(all_data),
                "page": page,
                "page_size": page_size,
                "has_more": end < len(all_data)
            }
        else:
            return {
                "data": [],
                "total": 0,
                "page": page,
                "page_size": page_size,
                "has_more": False
            }
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load data: {str(e)}"
        )


@router.get("/{dataset_id}/download")
async def download_dataset(
    dataset_id: int,
    format: str = Query("json", regex="^(json|csv|jsonl)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """下载数据集"""
    result = await db.execute(
        select(Dataset).where(
            Dataset.id == dataset_id,
            Dataset.user_id == current_user.id
        )
    )
    dataset = result.scalar_one_or_none()
    
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    try:
        storage = get_storage_client()
        
        if dataset.storage_type == "s3" and dataset.storage_path:
            key = dataset.storage_path.replace(f"s3://{storage.bucket}/", "")
            data = await storage.download_file(key)
            
            import json
            
            if format == "json":
                content = data
                content_type = "application/json"
                filename = f"{dataset.name}.json"
                
            elif format == "csv":
                all_data = json.loads(data.decode('utf-8'))
                if all_data:
                    import csv
                    import io
                    
                    output = io.StringIO()
                    writer = csv.DictWriter(output, fieldnames=all_data[0].keys())
                    writer.writeheader()
                    writer.writerows(all_data)
                    
                    content = output.getvalue().encode('utf-8')
                else:
                    content = b""
                content_type = "text/csv"
                filename = f"{dataset.name}.csv"
                
            elif format == "jsonl":
                all_data = json.loads(data.decode('utf-8'))
                lines = [json.dumps(item, ensure_ascii=False) for item in all_data]
                content = "\n".join(lines).encode('utf-8')
                content_type = "application/jsonl"
                filename = f"{dataset.name}.jsonl"
            
            # 生成 presigned URL
            import base64
            return {
                "download_url": f"data:{content_type};base64,{base64.b64encode(content).decode()}",
                "filename": filename,
                "content_type": content_type
            }
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Data file not found"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.delete("/{dataset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dataset(
    dataset_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """删除数据集"""
    result = await db.execute(
        select(Dataset).where(
            Dataset.id == dataset_id,
            Dataset.user_id == current_user.id
        )
    )
    dataset = result.scalar_one_or_none()
    
    if not dataset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found"
        )
    
    # 删除存储文件
    try:
        if dataset.storage_type == "s3" and dataset.storage_path:
            storage = get_storage_client()
            key = dataset.storage_path.replace(f"s3://{storage.bucket}/", "")
            await storage.delete_file(key)
    except:
        pass  # 忽略删除错误
    
    await db.delete(dataset)
    await db.commit()
    
    return None
