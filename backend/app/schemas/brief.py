from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime

class BriefBase(BaseModel):
    title: str = Field(..., description="Brief标题")
    brand_name: Optional[str] = Field(None, description="品牌名称")
    campaign_name: Optional[str] = Field(None, description="活动名称")
    product_category: Optional[str] = Field(None, description="产品品类")
    product_keywords: Optional[List[str]] = Field(default_factory=list, description="产品关键词")
    product_description: Optional[str] = Field(None, description="产品描述")
    target_gender: Optional[str] = Field(None, description="目标性别")
    target_age_min: Optional[int] = Field(None, description="目标年龄最小值")
    target_age_max: Optional[int] = Field(None, description="目标年龄最大值")
    target_cities: Optional[List[str]] = Field(default_factory=list, description="目标城市")
    target_city_levels: Optional[List[str]] = Field(default_factory=list, description="目标城市级别")
    content_style: Optional[str] = Field(None, description="内容风格")
    content_tone: Optional[str] = Field(None, description="内容调性")
    content_requirements: Optional[str] = Field(None, description="内容要求描述")
    preferred_blogger_types: Optional[List[str]] = Field(default_factory=list, description="偏好博主类型")
    min_followers: Optional[int] = Field(None, description="最小粉丝数")
    max_followers: Optional[int] = Field(None, description="最大粉丝数")
    budget_min: Optional[float] = Field(None, description="预算最小值")
    budget_max: Optional[float] = Field(None, description="预算最大值")
    specified_bloggers: Optional[List[str]] = Field(default_factory=list, description="指定博主列表")
    excluded_bloggers: Optional[List[str]] = Field(default_factory=list, description="排除博主列表")

class BriefCreate(BriefBase):
    created_by: str = Field(..., description="创建者ID")

class BriefUpdate(BaseModel):
    title: Optional[str] = None
    brand_name: Optional[str] = None
    campaign_name: Optional[str] = None
    product_category: Optional[str] = None
    product_keywords: Optional[List[str]] = None
    product_description: Optional[str] = None
    target_gender: Optional[str] = None
    target_age_min: Optional[int] = None
    target_age_max: Optional[int] = None
    target_cities: Optional[List[str]] = None
    target_city_levels: Optional[List[str]] = None
    content_style: Optional[str] = None
    content_tone: Optional[str] = None
    content_requirements: Optional[str] = None
    preferred_blogger_types: Optional[List[str]] = None
    min_followers: Optional[int] = None
    max_followers: Optional[int] = None
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    specified_bloggers: Optional[List[str]] = None
    excluded_bloggers: Optional[List[str]] = None

class BriefResponse(BriefBase):
    id: int
    original_filename: Optional[str] = None
    file_path: Optional[str] = None
    file_type: Optional[str] = None
    raw_content: Optional[str] = None
    parse_status: str
    parse_error: Optional[str] = None
    created_by: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class BriefParseStatus(BaseModel):
    brief_id: int
    status: str
    progress: float
    error_message: Optional[str] = None
    estimated_completion: Optional[datetime] = None

class BriefParseResult(BaseModel):
    brief_id: int
    success: bool
    parsed_data: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    processing_time: float

class DocumentUploadRequest(BaseModel):
    title: str
    description: Optional[str] = None
    created_by: str

class DocumentUploadResponse(BaseModel):
    brief_id: int
    file_id: str
    upload_url: str
    parse_task_id: Optional[str] = None
    message: str