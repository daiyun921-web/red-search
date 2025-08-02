from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
import os
import uuid
from pathlib import Path

from app.db.database import get_db
from app.core.config import settings
from app.services.file_service import FileService

router = APIRouter()
file_service = FileService()

@router.post("/file")
async def upload_file(
    file: UploadFile = File(...),
    category: str = Form("general"),
    db: Session = Depends(get_db)
):
    """通用文件上传"""
    try:
        # 验证文件类型
        allowed_extensions = {
            'document': ['.docx', '.pdf', '.txt'],
            'data': ['.xlsx', '.csv'],
            'image': ['.jpg', '.jpeg', '.png', '.gif'],
            'general': ['.docx', '.pdf', '.txt', '.xlsx', '.csv']
        }
        
        file_ext = Path(file.filename).suffix.lower()
        if category in allowed_extensions and file_ext not in allowed_extensions[category]:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件类型。{category}类别支持: {', '.join(allowed_extensions[category])}"
            )
        
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        filename = f"{file_id}{file_ext}"
        
        # 创建分类目录
        upload_dir = Path(settings.UPLOAD_DIR) / category
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # 保存文件
        file_path = upload_dir / filename
        content = await file.read()
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        # 记录文件信息
        file_info = await file_service.save_file_info(
            db=db,
            file_id=file_id,
            original_filename=file.filename,
            file_path=str(file_path),
            file_size=len(content),
            content_type=file.content_type,
            category=category
        )
        
        return {
            "file_id": file_id,
            "filename": file.filename,
            "file_path": str(file_path),
            "file_size": len(content),
            "content_type": file.content_type,
            "category": category,
            "upload_url": f"/uploads/{category}/{filename}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文件上传失败: {str(e)}")

@router.post("/files/batch")
async def upload_multiple_files(
    files: List[UploadFile] = File(...),
    category: str = Form("general"),
    db: Session = Depends(get_db)
):
    """批量文件上传"""
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="单次最多上传10个文件")
    
    results = []
    errors = []
    
    for file in files:
        try:
            # 重用单文件上传逻辑
            result = await upload_file(file, category, db)
            results.append(result)
        except Exception as e:
            errors.append({
                "filename": file.filename,
                "error": str(e)
            })
    
    return {
        "success_count": len(results),
        "error_count": len(errors),
        "results": results,
        "errors": errors
    }

@router.get("/files")
async def list_uploaded_files(
    category: str = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """获取已上传文件列表"""
    return await file_service.list_files(
        db=db,
        category=category,
        skip=skip,
        limit=limit
    )

@router.delete("/file/{file_id}")
async def delete_file(
    file_id: str,
    db: Session = Depends(get_db)
):
    """删除文件"""
    try:
        success = await file_service.delete_file(db, file_id)
        if not success:
            raise HTTPException(status_code=404, detail="文件不存在")
        return {"message": "文件删除成功"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文件删除失败: {str(e)}")

@router.get("/file/{file_id}/info")
async def get_file_info(
    file_id: str,
    db: Session = Depends(get_db)
):
    """获取文件信息"""
    file_info = await file_service.get_file_info(db, file_id)
    if not file_info:
        raise HTTPException(status_code=404, detail="文件不存在")
    return file_info