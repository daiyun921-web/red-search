from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.schemas.recommendation import (
    RecommendationRequest,
    RecommendationResponse,
    RecommendationBatchResponse,
    RecommendationFeedback
)
from app.services.recommendation_service import RecommendationService

router = APIRouter()
recommendation_service = RecommendationService()

@router.post("/generate", response_model=RecommendationBatchResponse)
async def generate_recommendations(
    request: RecommendationRequest,
    db: Session = Depends(get_db)
):
    """生成博主推荐"""
    try:
        result = await recommendation_service.generate_recommendations(
            db=db,
            brief_id=request.brief_id,
            count=request.count,
            algorithm_params=request.algorithm_params
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"推荐生成失败: {str(e)}")

@router.get("/batch/{batch_id}", response_model=RecommendationBatchResponse)
async def get_recommendation_batch(
    batch_id: str,
    db: Session = Depends(get_db)
):
    """获取推荐批次详情"""
    batch = await recommendation_service.get_recommendation_batch(db, batch_id)
    if not batch:
        raise HTTPException(status_code=404, detail="推荐批次不存在")
    return batch

@router.get("/batch/{batch_id}/results", response_model=List[RecommendationResponse])
async def get_batch_recommendations(
    batch_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    min_score: Optional[float] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取批次推荐结果"""
    return await recommendation_service.get_batch_recommendations(
        db=db,
        batch_id=batch_id,
        skip=skip,
        limit=limit,
        min_score=min_score,
        status=status
    )

@router.get("/brief/{brief_id}", response_model=List[RecommendationBatchResponse])
async def get_brief_recommendation_batches(
    brief_id: int,
    db: Session = Depends(get_db)
):
    """获取Brief的所有推荐批次"""
    return await recommendation_service.get_brief_recommendation_batches(db, brief_id)

@router.post("/feedback")
async def submit_recommendation_feedback(
    feedback: RecommendationFeedback,
    db: Session = Depends(get_db)
):
    """提交推荐反馈"""
    try:
        result = await recommendation_service.submit_feedback(
            db=db,
            recommendation_id=feedback.recommendation_id,
            feedback_type=feedback.feedback_type,
            reason=feedback.reason,
            is_adopted=feedback.is_adopted
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"反馈提交失败: {str(e)}")

@router.put("/batch/{batch_id}/status")
async def update_batch_status(
    batch_id: str,
    status: str,
    db: Session = Depends(get_db)
):
    """更新推荐批次状态"""
    try:
        result = await recommendation_service.update_batch_status(db, batch_id, status)
        if not result:
            raise HTTPException(status_code=404, detail="推荐批次不存在")
        return {"message": "状态更新成功"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"状态更新失败: {str(e)}")

@router.get("/stats/performance")
async def get_recommendation_performance(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取推荐性能统计"""
    return await recommendation_service.get_performance_stats(
        db=db,
        start_date=start_date,
        end_date=end_date
    )

@router.post("/export")
async def export_recommendations(
    batch_id: str,
    format: str = Query("xlsx", regex="^(xlsx|csv)$"),
    selected_ids: Optional[List[int]] = None,
    db: Session = Depends(get_db)
):
    """导出推荐结果"""
    try:
        result = await recommendation_service.export_recommendations(
            db=db,
            batch_id=batch_id,
            format=format,
            selected_ids=selected_ids
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"导出失败: {str(e)}")

@router.post("/rerank")
async def rerank_recommendations(
    batch_id: str,
    manual_adjustments: dict,
    db: Session = Depends(get_db)
):
    """手动调整推荐排序"""
    try:
        result = await recommendation_service.rerank_recommendations(
            db=db,
            batch_id=batch_id,
            manual_adjustments=manual_adjustments
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"重排序失败: {str(e)}")