from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import json
from datetime import datetime
import asyncio

from app.models.brief import Brief
from app.schemas.brief import BriefCreate, BriefUpdate, BriefParseResult
from app.services.deepseek_service import DeepSeekService
from app.utils.document_parser import DocumentParser
from app.utils.text_processing import TextProcessor

class BriefService:
    def __init__(self):
        self.deepseek_service = DeepSeekService()
        self.document_parser = DocumentParser()
        self.text_processor = TextProcessor()
    
    async def get_briefs(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        brand: Optional[str] = None,
        status: Optional[str] = None,
        created_by: Optional[int] = None
    ) -> List[Brief]:
        """获取Brief列表"""
        query = db.query(Brief)
        
        if search:
            query = query.filter(
                Brief.title.ilike(f"%{search}%")
            )
        
        if brand:
            query = query.filter(
                Brief.brand_info.contains({"brand_name": brand})
            )
        
        if status:
            query = query.filter(Brief.parse_status == status)
        
        if created_by:
            query = query.filter(Brief.created_by == created_by)
        
        return query.order_by(Brief.created_at.desc()).offset(skip).limit(limit).all()
    
    async def get_brief_by_id(self, db: Session, brief_id: int) -> Optional[Brief]:
        """根据ID获取Brief"""
        return db.query(Brief).filter(Brief.id == brief_id).first()
    
    async def create_brief(self, db: Session, brief_data: BriefCreate, created_by: int) -> Brief:
        """创建Brief"""
        brief = Brief(
            **brief_data.dict(),
            created_by=created_by,
            parse_status="pending"
        )
        
        # 如果有结构化信息，生成向量
        if brief.brand_info or brief.product_info or brief.target_audience:
            text_content = self._build_text_content(brief)
            embedding = await self.deepseek_service.get_embedding(text_content)
            brief.embedding_vector = embedding
        
        db.add(brief)
        db.commit()
        db.refresh(brief)
        return brief
    
    async def update_brief(
        self, 
        db: Session, 
        brief_id: int, 
        brief_update: BriefUpdate
    ) -> Optional[Brief]:
        """更新Brief"""
        brief = await self.get_brief_by_id(db, brief_id)
        if not brief:
            return None
        
        # 更新字段
        update_data = brief_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(brief, field, value)
        
        # 如果关键信息发生变化，重新生成向量
        if any(field in update_data for field in ['brand_info', 'product_info', 'target_audience']):
            text_content = self._build_text_content(brief)
            embedding = await self.deepseek_service.get_embedding(text_content)
            brief.embedding_vector = embedding
        
        brief.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(brief)
        return brief
    
    async def delete_brief(self, db: Session, brief_id: int) -> bool:
        """删除Brief"""
        brief = await self.get_brief_by_id(db, brief_id)
        if not brief:
            return False
        
        db.delete(brief)
        db.commit()
        return True
    
    async def upload_and_parse_document(
        self, 
        db: Session, 
        brief_id: int, 
        file_path: str
    ) -> BriefParseResult:
        """上传并解析文档"""
        brief = await self.get_brief_by_id(db, brief_id)
        if not brief:
            raise ValueError("Brief不存在")
        
        try:
            # 更新解析状态
            brief.parse_status = "parsing"
            brief.original_document_path = file_path
            db.commit()
            
            # 解析文档
            parsed_content = await self.document_parser.parse_document(file_path)
            
            # 使用AI提取结构化信息
            structured_info = await self._extract_structured_info(parsed_content)
            
            # 更新Brief信息
            brief.original_document_content = parsed_content
            brief.brand_info = structured_info.get('brand_info', {})
            brief.campaign_info = structured_info.get('campaign_info', {})
            brief.product_info = structured_info.get('product_info', {})
            brief.target_audience = structured_info.get('target_audience', {})
            brief.content_requirements = structured_info.get('content_requirements', {})
            brief.blogger_requirements = structured_info.get('blogger_requirements', {})
            brief.parse_status = "completed"
            
            # 生成向量
            text_content = self._build_text_content(brief)
            embedding = await self.deepseek_service.get_embedding(text_content)
            brief.embedding_vector = embedding
            
            db.commit()
            db.refresh(brief)
            
            return BriefParseResult(
                success=True,
                brief_id=brief.id,
                extracted_info=structured_info,
                message="文档解析成功"
            )
            
        except Exception as e:
            # 更新解析状态为失败
            brief.parse_status = "failed"
            brief.parse_error_message = str(e)
            db.commit()
            
            return BriefParseResult(
                success=False,
                brief_id=brief.id,
                error_message=str(e),
                message="文档解析失败"
            )
    
    async def reparse_document(self, db: Session, brief_id: int) -> BriefParseResult:
        """重新解析文档"""
        brief = await self.get_brief_by_id(db, brief_id)
        if not brief or not brief.original_document_path:
            raise ValueError("Brief不存在或没有原始文档")
        
        return await self.upload_and_parse_document(
            db, brief_id, brief.original_document_path
        )
    
    async def get_parse_status(self, db: Session, brief_id: int) -> Dict[str, Any]:
        """获取解析状态"""
        brief = await self.get_brief_by_id(db, brief_id)
        if not brief:
            raise ValueError("Brief不存在")
        
        return {
            "brief_id": brief.id,
            "status": brief.parse_status,
            "error_message": brief.parse_error_message,
            "has_document": bool(brief.original_document_path),
            "has_structured_info": bool(
                brief.brand_info or brief.product_info or brief.target_audience
            ),
            "has_embedding": bool(brief.embedding_vector),
            "updated_at": brief.updated_at
        }
    
    async def generate_embedding(self, db: Session, brief_id: int) -> bool:
        """生成Brief的语义向量"""
        brief = await self.get_brief_by_id(db, brief_id)
        if not brief:
            return False
        
        text_content = self._build_text_content(brief)
        if not text_content.strip():
            return False
        
        try:
            embedding = await self.deepseek_service.get_embedding(text_content)
            brief.embedding_vector = embedding
            brief.updated_at = datetime.utcnow()
            db.commit()
            return True
        except Exception:
            return False
    
    async def _extract_structured_info(self, document_content: str) -> Dict[str, Any]:
        """使用AI提取结构化信息"""
        prompt = f"""
        请从以下营销Brief文档中提取结构化信息，返回JSON格式：
        
        文档内容：
        {document_content}
        
        请提取以下信息（如果文档中没有相关信息，对应字段可以为空）：
        
        {{
            "brand_info": {{
                "brand_name": "品牌名称",
                "brand_description": "品牌描述",
                "brand_values": ["品牌价值观"]
            }},
            "campaign_info": {{
                "campaign_name": "活动名称",
                "campaign_type": "活动类型",
                "campaign_goals": ["活动目标"],
                "timeline": "时间安排"
            }},
            "product_info": {{
                "product_name": "产品名称",
                "product_category": "产品类别",
                "product_features": ["产品特点"],
                "price_range": "价格区间"
            }},
            "target_audience": {{
                "age_range": "年龄范围",
                "gender": "性别",
                "interests": ["兴趣爱好"],
                "location": "地理位置",
                "income_level": "收入水平"
            }},
            "content_requirements": {{
                "content_type": ["内容类型"],
                "content_style": "内容风格",
                "key_messages": ["关键信息"],
                "hashtags": ["话题标签"],
                "posting_schedule": "发布时间要求"
            }},
            "blogger_requirements": {{
                "follower_range": "粉丝数要求",
                "categories": ["博主类别"],
                "location_preference": "地域偏好",
                "engagement_rate": "互动率要求",
                "collaboration_type": "合作方式"
            }}
        }}
        
        只返回JSON，不要其他说明文字。
        """
        
        try:
            response = await self.deepseek_service.chat_completion(prompt)
            # 尝试解析JSON
            structured_info = json.loads(response)
            return structured_info
        except Exception as e:
            # 如果AI解析失败，返回空结构
            return {
                "brand_info": {},
                "campaign_info": {},
                "product_info": {},
                "target_audience": {},
                "content_requirements": {},
                "blogger_requirements": {}
            }
    
    def _build_text_content(self, brief: Brief) -> str:
        """构建Brief的文本内容用于向量化"""
        content_parts = []
        
        if brief.title:
            content_parts.append(f"标题: {brief.title}")
        
        if brief.brand_info:
            brand_name = brief.brand_info.get('brand_name')
            if brand_name:
                content_parts.append(f"品牌: {brand_name}")
            
            brand_desc = brief.brand_info.get('brand_description')
            if brand_desc:
                content_parts.append(f"品牌描述: {brand_desc}")
        
        if brief.product_info:
            product_name = brief.product_info.get('product_name')
            if product_name:
                content_parts.append(f"产品: {product_name}")
            
            product_category = brief.product_info.get('product_category')
            if product_category:
                content_parts.append(f"产品类别: {product_category}")
        
        if brief.target_audience:
            interests = brief.target_audience.get('interests', [])
            if interests:
                content_parts.append(f"目标兴趣: {', '.join(interests)}")
            
            location = brief.target_audience.get('location')
            if location:
                content_parts.append(f"目标地域: {location}")
        
        if brief.content_requirements:
            content_type = brief.content_requirements.get('content_type', [])
            if content_type:
                content_parts.append(f"内容类型: {', '.join(content_type)}")
            
            content_style = brief.content_requirements.get('content_style')
            if content_style:
                content_parts.append(f"内容风格: {content_style}")
        
        if brief.blogger_requirements:
            categories = brief.blogger_requirements.get('categories', [])
            if categories:
                content_parts.append(f"博主类别: {', '.join(categories)}")
        
        return " ".join(content_parts)