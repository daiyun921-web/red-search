from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.schemas.blogger import BloggerResponse

class RecommendationRequest(BaseModel):
    brief_id: int = Field(..., description="Brief ID")
    count: int = Field(20, ge=1, le=100, description="推荐数量")
    algorithm_params: Optional[Dict[str, Any]] = Field(default_factory=dict, description="算法参数")
    filters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="过滤条件")

class RecommendationResponse(BaseModel):
    id: int
    brief_id: int
    blogger_id: int
    blogger: BloggerResponse
    similarity_score: float
    final_score: float
    content_similarity: Optional[float] = None
    audience_match: Optional[float] = None
    style_match: Optional[float] = None
    price_match: Optional[float] = None
    quality_score: Optional[float] = None
    match_reasons: List[str]
    match_tags: List[str]
    status: str
    rank_position: int
    user_feedback: Optional[str] = None
    feedback_reason: Optional[str] = None
    is_finally_adopted: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class RecommendationBatchResponse(BaseModel):
    id: int
    batch_id: str
    brief_id: int
    recommendation_count: int
    algorithm_params: Dict[str, Any]
    status: str
    total_candidates: Optional[int] = None
    filtered_candidates: Optional[int] = None
    execution_time: Optional[float] = None
    error_message: Optional[str] = None
    created_by: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    recommendations: Optional[List[RecommendationResponse]] = None
    
    class Config:
        from_attributes = True

class RecommendationFeedback(BaseModel):
    recommendation_id: int
    feedback_type: str = Field(..., regex="^(positive|negative|neutral)$")
    reason: Optional[str] = None
    is_adopted: bool = False

class RecommendationExportRequest(BaseModel):
    batch_id: str
    format: str = Field("xlsx", regex="^(xlsx|csv)$")
    selected_ids: Optional[List[int]] = None
    include_details: bool = True

class RecommendationExportResponse(BaseModel):
    download_url: str
    filename: str
    file_size: int
    expires_at: datetime

class RecommendationStats(BaseModel):
    total_recommendations: int
    avg_similarity_score: float
    adoption_rate: float
    top_match_reasons: List[Dict[str, Any]]
    performance_by_category: List[Dict[str, Any]]
    feedback_distribution: Dict[str, int]

class AlgorithmParams(BaseModel):
    content_weight: float = Field(0.4, ge=0, le=1)
    audience_weight: float = Field(0.3, ge=0, le=1)
    style_weight: float = Field(0.2, ge=0, le=1)
    price_weight: float = Field(0.1, ge=0, le=1)
    similarity_threshold: float = Field(0.6, ge=0, le=1)
    diversity_factor: float = Field(0.1, ge=0, le=1)
    boost_verified: bool = True
    boost_high_engagement: bool = True

class RerankRequest(BaseModel):
    batch_id: str
    manual_adjustments: Dict[int, Dict[str, Any]]  # recommendation_id -> adjustments
    algorithm_params: Optional[AlgorithmParams] = None

class RecommendationPerformance(BaseModel):
    period: str
    total_batches: int
    avg_execution_time: float
    success_rate: float
    avg_adoption_rate: float
    top_performing_categories: List[Dict[str, Any]]
    algorithm_performance: Dict[str, Any]