from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
import pandas as pd
import io

from app.db.database import get_db
from app.models.blogger import Blogger
from app.schemas.blogger import BloggerCreate, BloggerResponse, BloggerUpdate
from app.services.blogger_service import BloggerService

router = APIRouter()
blogger_service = BloggerService()

@router.get("/", response_model=List[BloggerResponse])
async def get_bloggers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    min_followers: Optional[int] = Query(None),
    max_followers: Optional[int] = Query(None),
    city: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取博主列表"""
    return await blogger_service.get_bloggers(
        db=db,
        skip=skip,
        limit=limit,
        search=search,
        category=category,
        min_followers=min_followers,
        max_followers=max_followers,
        city=city
    )

@router.get("/{blogger_id}", response_model=BloggerResponse)
async def get_blogger(blogger_id: int, db: Session = Depends(get_db)):
    """获取单个博主详情"""
    blogger = await blogger_service.get_blogger_by_id(db, blogger_id)
    if not blogger:
        raise HTTPException(status_code=404, detail="博主不存在")
    return blogger

@router.post("/", response_model=BloggerResponse)
async def create_blogger(blogger: BloggerCreate, db: Session = Depends(get_db)):
    """创建博主"""
    return await blogger_service.create_blogger(db, blogger)

@router.put("/{blogger_id}", response_model=BloggerResponse)
async def update_blogger(
    blogger_id: int,
    blogger_update: BloggerUpdate,
    db: Session = Depends(get_db)
):
    """更新博主信息"""
    blogger = await blogger_service.update_blogger(db, blogger_id, blogger_update)
    if not blogger:
        raise HTTPException(status_code=404, detail="博主不存在")
    return blogger

@router.delete("/{blogger_id}")
async def delete_blogger(blogger_id: int, db: Session = Depends(get_db)):
    """删除博主"""
    success = await blogger_service.delete_blogger(db, blogger_id)
    if not success:
        raise HTTPException(status_code=404, detail="博主不存在")
    return {"message": "博主删除成功"}

@router.post("/batch-import")
async def batch_import_bloggers(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """批量导入博主数据"""
    if not file.filename.endswith(('.xlsx', '.csv')):
        raise HTTPException(status_code=400, detail="仅支持 .xlsx 和 .csv 文件")
    
    try:
        content = await file.read()
        
        if file.filename.endswith('.xlsx'):
            df = pd.read_excel(io.BytesIO(content))
        else:
            df = pd.read_csv(io.StringIO(content.decode('utf-8')))
        
        result = await blogger_service.batch_import_bloggers(db, df)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文件处理失败: {str(e)}")

@router.get("/stats/overview")
async def get_blogger_stats(db: Session = Depends(get_db)):
    """获取博主统计概览"""
    return await blogger_service.get_blogger_stats(db)

@router.post("/search/semantic")
async def semantic_search(
    query: str,
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """语义搜索博主"""
    return await blogger_service.semantic_search(db, query, limit)