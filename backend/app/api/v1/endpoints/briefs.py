from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.schemas.brief import BriefCreate, BriefResponse, BriefUpdate
from app.services.brief_service import BriefService

router = APIRouter()
brief_service = BriefService()

@router.get("/", response_model=List[BriefResponse])
async def get_briefs(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    search: Optional[str] = Query(None),
    brand: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取Brief列表"""
    return await brief_service.get_briefs(
        db=db,
        skip=skip,
        limit=limit,
        search=search,
        brand=brand,
        status=status
    )

@router.get("/{brief_id}", response_model=BriefResponse)
async def get_brief(brief_id: int, db: Session = Depends(get_db)):
    """获取单个Brief详情"""
    brief = await brief_service.get_brief_by_id(db, brief_id)
    if not brief:
        raise HTTPException(status_code=404, detail="Brief不存在")
    return brief

@router.post("/", response_model=BriefResponse)
async def create_brief(brief: BriefCreate, db: Session = Depends(get_db)):
    """创建Brief"""
    return await brief_service.create_brief(db, brief)

@router.put("/{brief_id}", response_model=BriefResponse)
async def update_brief(
    brief_id: int,
    brief_update: BriefUpdate,
    db: Session = Depends(get_db)
):
    """更新Brief信息"""
    brief = await brief_service.update_brief(db, brief_id, brief_update)
    if not brief:
        raise HTTPException(status_code=404, detail="Brief不存在")
    return brief

@router.delete("/{brief_id}")
async def delete_brief(brief_id: int, db: Session = Depends(get_db)):
    """删除Brief"""
    success = await brief_service.delete_brief(db, brief_id)
    if not success:
        raise HTTPException(status_code=404, detail="Brief不存在")
    return {"message": "Brief删除成功"}

@router.post("/upload")
async def upload_brief_document(
    file: UploadFile = File(...),
    title: str = Query(...),
    db: Session = Depends(get_db)
):
    """上传Brief文档并解析"""
    if not file.filename.endswith(('.docx', '.pdf', '.txt')):
        raise HTTPException(status_code=400, detail="仅支持 .docx, .pdf 和 .txt 文件")
    
    try:
        result = await brief_service.upload_and_parse_document(
            db=db,
            file=file,
            title=title
        )
        return result
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文档处理失败: {str(e)}")

@router.post("/{brief_id}/parse")
async def parse_brief(brief_id: int, db: Session = Depends(get_db)):
    """重新解析Brief文档"""
    try:
        result = await brief_service.parse_brief_document(db, brief_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"解析失败: {str(e)}")

@router.get("/{brief_id}/parse-status")
async def get_parse_status(brief_id: int, db: Session = Depends(get_db)):
    """获取Brief解析状态"""
    status = await brief_service.get_parse_status(db, brief_id)
    if not status:
        raise HTTPException(status_code=404, detail="Brief不存在")
    return status

@router.post("/{brief_id}/generate-embedding")
async def generate_embedding(brief_id: int, db: Session = Depends(get_db)):
    """生成Brief语义向量"""
    try:
        result = await brief_service.generate_embedding(db, brief_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"向量生成失败: {str(e)}")