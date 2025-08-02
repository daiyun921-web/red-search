from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base

class Recommendation(Base):
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 关联信息
    brief_id = Column(Integer, ForeignKey("briefs.id"), nullable=False)
    blogger_id = Column(Integer, ForeignKey("bloggers.id"), nullable=False)
    
    # 推荐分数
    similarity_score = Column(Float, nullable=False)  # 相似度分数
    final_score = Column(Float, nullable=False)  # 最终推荐分数
    
    # 分数详情
    content_similarity = Column(Float)  # 内容相似度
    audience_match = Column(Float)  # 受众匹配度
    style_match = Column(Float)  # 风格匹配度
    price_match = Column(Float)  # 价格匹配度
    quality_score = Column(Float)  # 质量分数
    
    # 匹配详情
    match_reasons = Column(JSON)  # 匹配原因列表
    match_tags = Column(JSON)  # 匹配标签
    
    # 推荐状态
    status = Column(String(20), default="recommended")  # 状态: recommended, selected, rejected, adopted
    rank_position = Column(Integer)  # 推荐排名位置
    
    # 用户反馈
    user_feedback = Column(String(20))  # 用户反馈: positive, negative, neutral
    feedback_reason = Column(Text)  # 反馈原因
    is_finally_adopted = Column(Boolean, default=False)  # 是否最终被采用
    
    # 推荐批次信息
    recommendation_batch_id = Column(String(100))  # 推荐批次ID
    algorithm_version = Column(String(20))  # 算法版本
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    brief = relationship("Brief", backref="recommendations")
    blogger = relationship("Blogger", backref="recommendations")
    
    def __repr__(self):
        return f"<Recommendation(id={self.id}, brief_id={self.brief_id}, blogger_id={self.blogger_id}, score={self.final_score})>"

class RecommendationBatch(Base):
    __tablename__ = "recommendation_batches"
    
    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(String(100), unique=True, nullable=False)  # 批次唯一ID
    brief_id = Column(Integer, ForeignKey("briefs.id"), nullable=False)
    
    # 推荐参数
    recommendation_count = Column(Integer, default=20)  # 推荐数量
    algorithm_params = Column(JSON)  # 算法参数
    
    # 执行信息
    status = Column(String(20), default="pending")  # 状态: pending, processing, completed, failed
    total_candidates = Column(Integer)  # 候选博主总数
    filtered_candidates = Column(Integer)  # 过滤后候选数
    execution_time = Column(Float)  # 执行时间(秒)
    
    # 错误信息
    error_message = Column(Text)  # 错误信息
    
    # 创建者
    created_by = Column(String(100))  # 创建者ID
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    brief = relationship("Brief", backref="recommendation_batches")
    
    def __repr__(self):
        return f"<RecommendationBatch(id={self.id}, batch_id='{self.batch_id}', status='{self.status}')>"