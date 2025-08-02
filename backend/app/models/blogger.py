from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, Boolean
from sqlalchemy.sql import func
from app.db.database import Base

class Blogger(Base):
    __tablename__ = "bloggers"
    
    id = Column(Integer, primary_key=True, index=True)
    blogger_id = Column(String(100), unique=True, index=True, nullable=False)  # 博主唯一ID
    nickname = Column(String(200), nullable=False)  # 昵称
    homepage_url = Column(String(500), nullable=False)  # 主页链接
    
    # 基础信息
    followers_count = Column(Integer, default=0)  # 粉丝数
    gender = Column(String(10))  # 性别
    age_range = Column(String(20))  # 年龄段
    city = Column(String(100))  # 城市
    city_level = Column(String(10))  # 城市级别
    
    # 内容标签
    tags = Column(JSON)  # 标签列表
    categories = Column(JSON)  # 分类列表
    content_style = Column(String(100))  # 内容风格
    
    # 商业信息
    price_range_min = Column(Float)  # 报价区间最小值
    price_range_max = Column(Float)  # 报价区间最大值
    cooperation_types = Column(JSON)  # 合作类型
    
    # 数据统计
    avg_likes = Column(Float, default=0)  # 平均点赞数
    avg_comments = Column(Float, default=0)  # 平均评论数
    avg_shares = Column(Float, default=0)  # 平均分享数
    engagement_rate = Column(Float, default=0)  # 互动率
    
    # 向量特征
    embedding_vector = Column(JSON)  # 语义向量
    
    # 状态信息
    is_active = Column(Boolean, default=True)  # 是否活跃
    is_verified = Column(Boolean, default=False)  # 是否认证
    quality_score = Column(Float, default=0)  # 质量评分
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Blogger(id={self.id}, nickname='{self.nickname}', followers={self.followers_count})>"