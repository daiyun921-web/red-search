from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional, Dict, Any, Tuple
import json
import uuid
from datetime import datetime
import numpy as np
from dataclasses import dataclass

from app.models.recommendation import Recommendation, RecommendationBatch
from app.models.blogger import Blogger
from app.models.brief import Brief
from app.schemas.recommendation import (
    RecommendationRequest, AlgorithmParams, RecommendationStats
)
from app.services.deepseek_service import DeepSeekService
from app.utils.recommendation_algorithm import RecommendationAlgorithm

@dataclass
class MatchScore:
    """匹配分数详情"""
    total_score: float
    semantic_score: float
    demographic_score: float
    engagement_score: float
    price_score: float
    location_score: float
    category_score: float
    reasons: List[str]

class RecommendationService:
    def __init__(self):
        self.deepseek_service = DeepSeekService()
        self.algorithm = RecommendationAlgorithm()
    
    async def generate_recommendations(
        self,
        db: Session,
        brief_id: int,
        request: RecommendationRequest,
        created_by: int
    ) -> str:
        """生成博主推荐"""
        # 获取Brief
        brief = db.query(Brief).filter(Brief.id == brief_id).first()
        if not brief:
            raise ValueError("Brief不存在")
        
        # 创建推荐批次
        batch_id = str(uuid.uuid4())
        batch = RecommendationBatch(
            batch_id=batch_id,
            brief_id=brief_id,
            algorithm_params=request.algorithm_params.dict() if request.algorithm_params else {},
            status="processing",
            created_by=created_by
        )
        db.add(batch)
        db.commit()
        
        try:
            # 获取候选博主
            candidate_bloggers = await self._get_candidate_bloggers(
                db, brief, request
            )
            
            # 计算匹配分数
            scored_bloggers = await self._calculate_match_scores(
                brief, candidate_bloggers, request.algorithm_params
            )
            
            # 排序和筛选
            top_bloggers = sorted(
                scored_bloggers, 
                key=lambda x: x[1].total_score, 
                reverse=True
            )[:request.max_results]
            
            # 保存推荐结果
            recommendations = []
            for rank, (blogger, score) in enumerate(top_bloggers, 1):
                recommendation = Recommendation(
                    batch_id=batch_id,
                    blogger_id=blogger.id,
                    rank=rank,
                    score=score.total_score,
                    semantic_score=score.semantic_score,
                    demographic_score=score.demographic_score,
                    engagement_score=score.engagement_score,
                    price_score=score.price_score,
                    location_score=score.location_score,
                    category_score=score.category_score,
                    match_reasons=score.reasons,
                    status="pending"
                )
                recommendations.append(recommendation)
            
            db.add_all(recommendations)
            
            # 更新批次状态
            batch.status = "completed"
            batch.total_recommendations = len(recommendations)
            batch.completed_at = datetime.utcnow()
            
            db.commit()
            
            return batch_id
            
        except Exception as e:
            # 更新批次状态为失败
            batch.status = "failed"
            batch.error_message = str(e)
            db.commit()
            raise e
    
    async def get_batch_details(
        self, 
        db: Session, 
        batch_id: str
    ) -> Optional[RecommendationBatch]:
        """获取推荐批次详情"""
        return db.query(RecommendationBatch).filter(
            RecommendationBatch.batch_id == batch_id
        ).first()
    
    async def get_batch_recommendations(
        self,
        db: Session,
        batch_id: str,
        skip: int = 0,
        limit: int = 50
    ) -> List[Recommendation]:
        """获取批次推荐结果"""
        return db.query(Recommendation).filter(
            Recommendation.batch_id == batch_id
        ).order_by(
            Recommendation.rank
        ).offset(skip).limit(limit).all()
    
    async def get_brief_batches(
        self,
        db: Session,
        brief_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[RecommendationBatch]:
        """获取Brief的所有推荐批次"""
        return db.query(RecommendationBatch).filter(
            RecommendationBatch.brief_id == brief_id
        ).order_by(
            RecommendationBatch.created_at.desc()
        ).offset(skip).limit(limit).all()
    
    async def submit_feedback(
        self,
        db: Session,
        recommendation_id: int,
        feedback_type: str,
        feedback_comment: Optional[str] = None
    ) -> bool:
        """提交推荐反馈"""
        recommendation = db.query(Recommendation).filter(
            Recommendation.id == recommendation_id
        ).first()
        
        if not recommendation:
            return False
        
        recommendation.user_feedback = feedback_type
        recommendation.feedback_comment = feedback_comment
        recommendation.feedback_at = datetime.utcnow()
        
        # 根据反馈更新状态
        if feedback_type in ['accepted', 'contacted']:
            recommendation.status = 'accepted'
        elif feedback_type == 'rejected':
            recommendation.status = 'rejected'
        
        db.commit()
        return True
    
    async def update_batch_status(
        self,
        db: Session,
        batch_id: str,
        status: str
    ) -> bool:
        """更新推荐批次状态"""
        batch = await self.get_batch_details(db, batch_id)
        if not batch:
            return False
        
        batch.status = status
        batch.updated_at = datetime.utcnow()
        db.commit()
        return True
    
    async def get_recommendation_stats(
        self,
        db: Session,
        brief_id: Optional[int] = None,
        days: int = 30
    ) -> RecommendationStats:
        """获取推荐性能统计"""
        from datetime import timedelta
        
        # 基础查询
        query = db.query(RecommendationBatch)
        if brief_id:
            query = query.filter(RecommendationBatch.brief_id == brief_id)
        
        # 时间范围
        start_date = datetime.utcnow() - timedelta(days=days)
        query = query.filter(RecommendationBatch.created_at >= start_date)
        
        batches = query.all()
        
        # 统计数据
        total_batches = len(batches)
        completed_batches = len([b for b in batches if b.status == 'completed'])
        failed_batches = len([b for b in batches if b.status == 'failed'])
        
        # 推荐总数
        total_recommendations = sum(b.total_recommendations or 0 for b in batches)
        
        # 反馈统计
        feedback_query = db.query(Recommendation).join(RecommendationBatch)
        if brief_id:
            feedback_query = feedback_query.filter(RecommendationBatch.brief_id == brief_id)
        
        feedback_query = feedback_query.filter(
            RecommendationBatch.created_at >= start_date
        )
        
        recommendations = feedback_query.all()
        
        accepted_count = len([r for r in recommendations if r.user_feedback == 'accepted'])
        rejected_count = len([r for r in recommendations if r.user_feedback == 'rejected'])
        
        # 计算接受率
        acceptance_rate = 0.0
        if total_recommendations > 0:
            acceptance_rate = accepted_count / total_recommendations
        
        # 平均分数
        scores = [r.score for r in recommendations if r.score is not None]
        avg_score = sum(scores) / len(scores) if scores else 0.0
        
        return RecommendationStats(
            total_batches=total_batches,
            completed_batches=completed_batches,
            failed_batches=failed_batches,
            total_recommendations=total_recommendations,
            accepted_recommendations=accepted_count,
            rejected_recommendations=rejected_count,
            acceptance_rate=acceptance_rate,
            avg_recommendation_score=avg_score,
            period_days=days
        )
    
    async def export_recommendations(
        self,
        db: Session,
        batch_id: str,
        format: str = "csv"
    ) -> Dict[str, Any]:
        """导出推荐结果"""
        batch = await self.get_batch_details(db, batch_id)
        if not batch:
            raise ValueError("推荐批次不存在")
        
        recommendations = await self.get_batch_recommendations(db, batch_id, limit=1000)
        
        # 构建导出数据
        export_data = []
        for rec in recommendations:
            blogger = db.query(Blogger).filter(Blogger.id == rec.blogger_id).first()
            if blogger:
                export_data.append({
                    'rank': rec.rank,
                    'blogger_id': blogger.blogger_id,
                    'nickname': blogger.nickname,
                    'followers_count': blogger.followers_count,
                    'engagement_rate': blogger.engagement_rate,
                    'city': blogger.city,
                    'total_score': rec.score,
                    'semantic_score': rec.semantic_score,
                    'demographic_score': rec.demographic_score,
                    'engagement_score': rec.engagement_score,
                    'match_reasons': ', '.join(rec.match_reasons or []),
                    'user_feedback': rec.user_feedback,
                    'status': rec.status
                })
        
        return {
            'batch_id': batch_id,
            'data': export_data,
            'total_count': len(export_data),
            'format': format
        }
    
    async def rerank_recommendations(
        self,
        db: Session,
        batch_id: str,
        blogger_ids: List[int]
    ) -> bool:
        """手动调整推荐排序"""
        recommendations = db.query(Recommendation).filter(
            Recommendation.batch_id == batch_id,
            Recommendation.blogger_id.in_(blogger_ids)
        ).all()
        
        if len(recommendations) != len(blogger_ids):
            return False
        
        # 更新排序
        for new_rank, blogger_id in enumerate(blogger_ids, 1):
            for rec in recommendations:
                if rec.blogger_id == blogger_id:
                    rec.rank = new_rank
                    rec.updated_at = datetime.utcnow()
                    break
        
        db.commit()
        return True
    
    async def _get_candidate_bloggers(
        self,
        db: Session,
        brief: Brief,
        request: RecommendationRequest
    ) -> List[Blogger]:
        """获取候选博主"""
        query = db.query(Blogger).filter(Blogger.is_active == True)
        
        # 基础筛选条件
        if request.min_followers:
            query = query.filter(Blogger.followers_count >= request.min_followers)
        
        if request.max_followers:
            query = query.filter(Blogger.followers_count <= request.max_followers)
        
        if request.cities:
            query = query.filter(Blogger.city.in_(request.cities))
        
        if request.categories:
            # 简化处理，实际应该使用JSON查询
            pass
        
        if request.min_engagement_rate:
            query = query.filter(Blogger.engagement_rate >= request.min_engagement_rate)
        
        # 获取候选博主（限制数量以提高性能）
        candidates = query.limit(request.candidate_pool_size or 1000).all()
        
        return candidates
    
    async def _calculate_match_scores(
        self,
        brief: Brief,
        bloggers: List[Blogger],
        algorithm_params: Optional[AlgorithmParams]
    ) -> List[Tuple[Blogger, MatchScore]]:
        """计算匹配分数"""
        results = []
        
        # 默认权重
        weights = {
            'semantic': 0.3,
            'demographic': 0.2,
            'engagement': 0.2,
            'price': 0.15,
            'location': 0.1,
            'category': 0.05
        }
        
        if algorithm_params:
            weights.update(algorithm_params.dict())
        
        for blogger in bloggers:
            # 计算各项分数
            semantic_score = await self._calculate_semantic_score(brief, blogger)
            demographic_score = self._calculate_demographic_score(brief, blogger)
            engagement_score = self._calculate_engagement_score(blogger)
            price_score = self._calculate_price_score(brief, blogger)
            location_score = self._calculate_location_score(brief, blogger)
            category_score = self._calculate_category_score(brief, blogger)
            
            # 计算总分
            total_score = (
                semantic_score * weights['semantic'] +
                demographic_score * weights['demographic'] +
                engagement_score * weights['engagement'] +
                price_score * weights['price'] +
                location_score * weights['location'] +
                category_score * weights['category']
            )
            
            # 生成匹配原因
            reasons = self._generate_match_reasons(
                brief, blogger, semantic_score, demographic_score, 
                engagement_score, price_score, location_score, category_score
            )
            
            match_score = MatchScore(
                total_score=total_score,
                semantic_score=semantic_score,
                demographic_score=demographic_score,
                engagement_score=engagement_score,
                price_score=price_score,
                location_score=location_score,
                category_score=category_score,
                reasons=reasons
            )
            
            results.append((blogger, match_score))
        
        return results
    
    async def _calculate_semantic_score(self, brief: Brief, blogger: Blogger) -> float:
        """计算语义相似度分数"""
        if not brief.embedding_vector or not blogger.embedding_vector:
            return 0.0
        
        # 计算余弦相似度
        brief_vec = np.array(brief.embedding_vector)
        blogger_vec = np.array(blogger.embedding_vector)
        
        dot_product = np.dot(brief_vec, blogger_vec)
        norm_brief = np.linalg.norm(brief_vec)
        norm_blogger = np.linalg.norm(blogger_vec)
        
        if norm_brief == 0 or norm_blogger == 0:
            return 0.0
        
        similarity = dot_product / (norm_brief * norm_blogger)
        return max(0.0, similarity)  # 确保非负
    
    def _calculate_demographic_score(self, brief: Brief, blogger: Blogger) -> float:
        """计算人口统计学匹配分数"""
        score = 0.0
        
        if not brief.target_audience:
            return 0.5  # 默认分数
        
        target = brief.target_audience
        
        # 性别匹配
        if target.get('gender') and blogger.gender:
            if target['gender'].lower() == blogger.gender.lower():
                score += 0.3
        
        # 年龄匹配（简化处理）
        if target.get('age_range'):
            score += 0.2  # 假设匹配
        
        # 地域匹配
        if target.get('location') and blogger.city:
            if target['location'].lower() in blogger.city.lower():
                score += 0.3
        
        # 兴趣匹配
        if target.get('interests') and blogger.tags:
            interests = [i.lower() for i in target['interests']]
            tags = [t.lower() for t in blogger.tags]
            
            matches = len(set(interests) & set(tags))
            if matches > 0:
                score += min(0.2, matches * 0.05)
        
        return min(1.0, score)
    
    def _calculate_engagement_score(self, blogger: Blogger) -> float:
        """计算互动率分数"""
        if not blogger.engagement_rate:
            return 0.0
        
        # 将互动率转换为0-1分数
        # 假设5%以上的互动率为满分
        return min(1.0, blogger.engagement_rate / 0.05)
    
    def _calculate_price_score(self, brief: Brief, blogger: Blogger) -> float:
        """计算价格匹配分数"""
        if not blogger.price_range_min or not blogger.price_range_max:
            return 0.5  # 默认分数
        
        # 简化处理，假设Brief有预算信息
        # 实际应该从brief.campaign_info或其他字段获取预算
        return 0.7  # 默认较高分数
    
    def _calculate_location_score(self, brief: Brief, blogger: Blogger) -> float:
        """计算地域匹配分数"""
        if not brief.target_audience or not brief.target_audience.get('location'):
            return 0.5
        
        target_location = brief.target_audience['location'].lower()
        
        if not blogger.city:
            return 0.0
        
        blogger_city = blogger.city.lower()
        
        if target_location in blogger_city or blogger_city in target_location:
            return 1.0
        
        return 0.0
    
    def _calculate_category_score(self, brief: Brief, blogger: Blogger) -> float:
        """计算类别匹配分数"""
        if not brief.blogger_requirements or not brief.blogger_requirements.get('categories'):
            return 0.5
        
        required_categories = [c.lower() for c in brief.blogger_requirements['categories']]
        
        if not blogger.categories:
            return 0.0
        
        blogger_categories = [c.lower() for c in blogger.categories]
        
        matches = len(set(required_categories) & set(blogger_categories))
        if matches > 0:
            return min(1.0, matches / len(required_categories))
        
        return 0.0
    
    def _generate_match_reasons(
        self,
        brief: Brief,
        blogger: Blogger,
        semantic_score: float,
        demographic_score: float,
        engagement_score: float,
        price_score: float,
        location_score: float,
        category_score: float
    ) -> List[str]:
        """生成匹配原因"""
        reasons = []
        
        if semantic_score > 0.7:
            reasons.append("内容风格高度匹配")
        elif semantic_score > 0.5:
            reasons.append("内容风格较为匹配")
        
        if demographic_score > 0.7:
            reasons.append("目标受众高度匹配")
        
        if engagement_score > 0.8:
            reasons.append("互动率表现优秀")
        elif engagement_score > 0.6:
            reasons.append("互动率表现良好")
        
        if location_score > 0.8:
            reasons.append("地域位置匹配")
        
        if category_score > 0.8:
            reasons.append("博主类别匹配")
        
        if blogger.followers_count > 100000:
            reasons.append("粉丝数量充足")
        
        if blogger.is_verified:
            reasons.append("官方认证博主")
        
        return reasons[:5]  # 最多返回5个原因