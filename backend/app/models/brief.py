from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, Boolean
from sqlalchemy.sql import func
from app.db.database import Base

class Brief(Base):
    __tablename__ = "briefs"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)  # Brief标题
    
    # 原始文档信息
    original_filename = Column(String(500))  # 原始文件名
    file_path = Column(String(1000))  # 文件存储路径
    file_type = Column(String(20))  # 文件类型 (docx, pdf, txt)
    raw_content = Column(Text)  # 原始文本内容
    
    # 解析后的结构化信息
    brand_name = Column(String(200))  # 品牌名称
    campaign_name = Column(String(200))  # 活动名称
    
    # 产品信息
    product_category = Column(String(100))  # 产品品类
    product_keywords = Column(JSON)  # 产品关键词
    product_description = Column(Text)  # 产品描述
    
    # 目标受众
    target_gender = Column(String(20))  # 目标性别
    target_age_min = Column(Integer)  # 目标年龄最小值
    target_age_max = Column(Integer)  # 目标年龄最大值
    target_cities = Column(JSON)  # 目标城市
    target_city_levels = Column(JSON)  # 目标城市级别
    
    # 内容要求
    content_style = Column(String(100))  # 内容风格
    content_tone = Column(String(100))  # 内容调性
    content_requirements = Column(Text)  # 内容要求描述
    
    # 博主要求
    preferred_blogger_types = Column(JSON)  # 偏好博主类型
    min_followers = Column(Integer)  # 最小粉丝数
    max_followers = Column(Integer)  # 最大粉丝数
    budget_min = Column(Float)  # 预算最小值
    budget_max = Column(Float)  # 预算最大值
    
    # 指定博主
    specified_bloggers = Column(JSON)  # 指定博主列表
    excluded_bloggers = Column(JSON)  # 排除博主列表
    
    # 向量特征
    embedding_vector = Column(JSON)  # 语义向量
    
    # 解析状态
    parse_status = Column(String(20), default="pending")  # 解析状态: pending, processing, completed, failed
    parse_error = Column(Text)  # 解析错误信息
    
    # 创建者信息
    created_by = Column(String(100))  # 创建者ID
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Brief(id={self.id}, title='{self.title}', brand='{self.brand_name}')>"