from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional, Dict, Any
import pandas as pd
import json
from datetime import datetime

from app.models.blogger import Blogger
from app.schemas.blogger import BloggerCreate, BloggerUpdate, BloggerStats, BloggerImportResult
from app.services.deepseek_service import DeepSeekService
from app.utils.text_processing import TextProcessor

class BloggerService:
    def __init__(self):
        self.deepseek_service = DeepSeekService()
        self.text_processor = TextProcessor()
    
    async def get_bloggers(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        category: Optional[str] = None,
        min_followers: Optional[int] = None,
        max_followers: Optional[int] = None,
        city: Optional[str] = None
    ) -> List[Blogger]:
        """获取博主列表"""
        query = db.query(Blogger).filter(Blogger.is_active == True)
        
        if search:
            search_filter = or_(
                Blogger.nickname.ilike(f"%{search}%"),
                Blogger.blogger_id.ilike(f"%{search}%")
            )
            query = query.filter(search_filter)
        
        if category:
            query = query.filter(Blogger.categories.contains([category]))
        
        if min_followers is not None:
            query = query.filter(Blogger.followers_count >= min_followers)
        
        if max_followers is not None:
            query = query.filter(Blogger.followers_count <= max_followers)
        
        if city:
            query = query.filter(Blogger.city == city)
        
        return query.offset(skip).limit(limit).all()
    
    async def get_blogger_by_id(self, db: Session, blogger_id: int) -> Optional[Blogger]:
        """根据ID获取博主"""
        return db.query(Blogger).filter(Blogger.id == blogger_id).first()
    
    async def get_blogger_by_blogger_id(self, db: Session, blogger_id: str) -> Optional[Blogger]:
        """根据博主ID获取博主"""
        return db.query(Blogger).filter(Blogger.blogger_id == blogger_id).first()
    
    async def create_blogger(self, db: Session, blogger_data: BloggerCreate) -> Blogger:
        """创建博主"""
        # 检查博主ID是否已存在
        existing = await self.get_blogger_by_blogger_id(db, blogger_data.blogger_id)
        if existing:
            raise ValueError(f"博主ID {blogger_data.blogger_id} 已存在")
        
        # 创建博主实例
        blogger = Blogger(**blogger_data.dict())
        
        # 生成语义向量
        if blogger.tags or blogger.content_style:
            text_content = self._build_text_content(blogger)
            embedding = await self.deepseek_service.get_embedding(text_content)
            blogger.embedding_vector = embedding
        
        db.add(blogger)
        db.commit()
        db.refresh(blogger)
        return blogger
    
    async def update_blogger(
        self, 
        db: Session, 
        blogger_id: int, 
        blogger_update: BloggerUpdate
    ) -> Optional[Blogger]:
        """更新博主信息"""
        blogger = await self.get_blogger_by_id(db, blogger_id)
        if not blogger:
            return None
        
        # 更新字段
        update_data = blogger_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(blogger, field, value)
        
        # 如果标签或风格发生变化，重新生成向量
        if 'tags' in update_data or 'content_style' in update_data:
            text_content = self._build_text_content(blogger)
            embedding = await self.deepseek_service.get_embedding(text_content)
            blogger.embedding_vector = embedding
        
        blogger.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(blogger)
        return blogger
    
    async def delete_blogger(self, db: Session, blogger_id: int) -> bool:
        """删除博主（软删除）"""
        blogger = await self.get_blogger_by_id(db, blogger_id)
        if not blogger:
            return False
        
        blogger.is_active = False
        blogger.updated_at = datetime.utcnow()
        db.commit()
        return True
    
    async def batch_import_bloggers(
        self, 
        db: Session, 
        df: pd.DataFrame
    ) -> BloggerImportResult:
        """批量导入博主数据"""
        success_count = 0
        error_count = 0
        errors = []
        duplicates = []
        
        # 验证必需列
        required_columns = ['blogger_id', 'nickname', 'homepage_url']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"缺少必需列: {', '.join(missing_columns)}")
        
        for index, row in df.iterrows():
            try:
                # 检查是否已存在
                existing = await self.get_blogger_by_blogger_id(db, row['blogger_id'])
                if existing:
                    duplicates.append(row['blogger_id'])
                    continue
                
                # 构建博主数据
                blogger_data = self._build_blogger_from_row(row)
                
                # 创建博主
                await self.create_blogger(db, BloggerCreate(**blogger_data))
                success_count += 1
                
            except Exception as e:
                error_count += 1
                errors.append({
                    'row': index + 1,
                    'blogger_id': row.get('blogger_id', 'Unknown'),
                    'error': str(e)
                })
        
        return BloggerImportResult(
            success_count=success_count,
            error_count=error_count,
            total_count=len(df),
            errors=errors,
            duplicates=duplicates
        )
    
    async def get_blogger_stats(self, db: Session) -> BloggerStats:
        """获取博主统计信息"""
        total_count = db.query(Blogger).count()
        active_count = db.query(Blogger).filter(Blogger.is_active == True).count()
        verified_count = db.query(Blogger).filter(Blogger.is_verified == True).count()
        
        # 平均粉丝数
        avg_followers = db.query(func.avg(Blogger.followers_count)).scalar() or 0
        
        # 平均互动率
        avg_engagement = db.query(func.avg(Blogger.engagement_rate)).scalar() or 0
        
        # 热门分类
        # 这里需要特殊处理JSON字段，简化实现
        top_categories = []
        
        # 城市分布
        city_distribution = db.query(
            Blogger.city,
            func.count(Blogger.id).label('count')
        ).filter(
            Blogger.city.isnot(None),
            Blogger.is_active == True
        ).group_by(Blogger.city).order_by(
            func.count(Blogger.id).desc()
        ).limit(10).all()
        
        city_dist = [{'city': city, 'count': count} for city, count in city_distribution]
        
        # 价格区间分布
        price_ranges = [
            {'range': '0-1000', 'count': 0},
            {'range': '1000-5000', 'count': 0},
            {'range': '5000-10000', 'count': 0},
            {'range': '10000+', 'count': 0}
        ]
        
        return BloggerStats(
            total_count=total_count,
            active_count=active_count,
            verified_count=verified_count,
            avg_followers=avg_followers,
            avg_engagement_rate=avg_engagement,
            top_categories=top_categories,
            city_distribution=city_dist,
            price_range_distribution=price_ranges
        )
    
    async def semantic_search(
        self, 
        db: Session, 
        query: str, 
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """语义搜索博主"""
        # 生成查询向量
        query_embedding = await self.deepseek_service.get_embedding(query)
        
        # 获取所有有向量的博主
        bloggers = db.query(Blogger).filter(
            Blogger.embedding_vector.isnot(None),
            Blogger.is_active == True
        ).all()
        
        # 计算相似度
        results = []
        for blogger in bloggers:
            if blogger.embedding_vector:
                similarity = self._calculate_cosine_similarity(
                    query_embedding, 
                    blogger.embedding_vector
                )
                if similarity > 0.5:  # 阈值过滤
                    results.append({
                        'blogger': blogger,
                        'similarity_score': similarity,
                        'match_reasons': self._generate_match_reasons(blogger, query)
                    })
        
        # 按相似度排序
        results.sort(key=lambda x: x['similarity_score'], reverse=True)
        return results[:limit]
    
    def _build_text_content(self, blogger: Blogger) -> str:
        """构建博主的文本内容用于向量化"""
        content_parts = []
        
        if blogger.tags:
            content_parts.append(f"标签: {', '.join(blogger.tags)}")
        
        if blogger.categories:
            content_parts.append(f"分类: {', '.join(blogger.categories)}")
        
        if blogger.content_style:
            content_parts.append(f"风格: {blogger.content_style}")
        
        if blogger.city:
            content_parts.append(f"城市: {blogger.city}")
        
        return " ".join(content_parts)
    
    def _build_blogger_from_row(self, row: pd.Series) -> Dict[str, Any]:
        """从DataFrame行构建博主数据"""
        data = {
            'blogger_id': str(row['blogger_id']),
            'nickname': str(row['nickname']),
            'homepage_url': str(row['homepage_url']),
            'followers_count': int(row.get('followers_count', 0)),
            'gender': str(row.get('gender', '')) if pd.notna(row.get('gender')) else None,
            'city': str(row.get('city', '')) if pd.notna(row.get('city')) else None,
        }
        
        # 处理标签（假设是逗号分隔的字符串）
        if 'tags' in row and pd.notna(row['tags']):
            data['tags'] = [tag.strip() for tag in str(row['tags']).split(',')]
        
        # 处理价格区间
        if 'price_min' in row and pd.notna(row['price_min']):
            data['price_range_min'] = float(row['price_min'])
        
        if 'price_max' in row and pd.notna(row['price_max']):
            data['price_range_max'] = float(row['price_max'])
        
        return data
    
    def _calculate_cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """计算余弦相似度"""
        import numpy as np
        
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _generate_match_reasons(self, blogger: Blogger, query: str) -> List[str]:
        """生成匹配原因"""
        reasons = []
        
        query_lower = query.lower()
        
        # 检查标签匹配
        if blogger.tags:
            for tag in blogger.tags:
                if tag.lower() in query_lower:
                    reasons.append(f"标签匹配: {tag}")
        
        # 检查城市匹配
        if blogger.city and blogger.city.lower() in query_lower:
            reasons.append(f"城市匹配: {blogger.city}")
        
        # 检查风格匹配
        if blogger.content_style and blogger.content_style.lower() in query_lower:
            reasons.append(f"风格匹配: {blogger.content_style}")
        
        return reasons[:3]  # 最多返回3个原因