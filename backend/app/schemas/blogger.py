from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime

class BloggerBase(BaseModel):
    blogger_id: str = Field(..., description="博主唯一ID")
    nickname: str = Field(..., description="昵称")
    homepage_url: str = Field(..., description="主页链接")
    followers_count: int = Field(0, description="粉丝数")
    gender: Optional[str] = Field(None, description="性别")
    age_range: Optional[str] = Field(None, description="年龄段")
    city: Optional[str] = Field(None, description="城市")
    city_level: Optional[str] = Field(None, description="城市级别")
    tags: Optional[List[str]] = Field(default_factory=list, description="标签列表")
    categories: Optional[List[str]] = Field(default_factory=list, description="分类列表")
    content_style: Optional[str] = Field(None, description="内容风格")
    price_range_min: Optional[float] = Field(None, description="报价区间最小值")
    price_range_max: Optional[float] = Field(None, description="报价区间最大值")
    cooperation_types: Optional[List[str]] = Field(default_factory=list, description="合作类型")
    avg_likes: float = Field(0, description="平均点赞数")
    avg_comments: float = Field(0, description="平均评论数")
    avg_shares: float = Field(0, description="平均分享数")
    engagement_rate: float = Field(0, description="互动率")
    is_active: bool = Field(True, description="是否活跃")
    is_verified: bool = Field(False, description="是否认证")
    quality_score: float = Field(0, description="质量评分")

class BloggerCreate(BloggerBase):
    pass

class BloggerUpdate(BaseModel):
    nickname: Optional[str] = None
    homepage_url: Optional[str] = None
    followers_count: Optional[int] = None
    gender: Optional[str] = None
    age_range: Optional[str] = None
    city: Optional[str] = None
    city_level: Optional[str] = None
    tags: Optional[List[str]] = None
    categories: Optional[List[str]] = None
    content_style: Optional[str] = None
    price_range_min: Optional[float] = None
    price_range_max: Optional[float] = None
    cooperation_types: Optional[List[str]] = None
    avg_likes: Optional[float] = None
    avg_comments: Optional[float] = None
    avg_shares: Optional[float] = None
    engagement_rate: Optional[float] = None
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None
    quality_score: Optional[float] = None

class BloggerResponse(BloggerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class BloggerSearchResult(BaseModel):
    blogger: BloggerResponse
    similarity_score: float
    match_reasons: List[str]

class BloggerStats(BaseModel):
    total_count: int
    active_count: int
    verified_count: int
    avg_followers: float
    avg_engagement_rate: float
    top_categories: List[Dict[str, Any]]
    city_distribution: List[Dict[str, Any]]
    price_range_distribution: List[Dict[str, Any]]

class BloggerImportResult(BaseModel):
    success_count: int
    error_count: int
    total_count: int
    errors: List[Dict[str, Any]]
    duplicates: List[str]
    
class BloggerBatchImportRequest(BaseModel):
    file_url: str
    skip_duplicates: bool = True
    update_existing: bool = False