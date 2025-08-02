import numpy as np
from typing import List, Dict, Any, Tuple, Optional
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import logging

logger = logging.getLogger(__name__)

class RecommendationAlgorithm:
    """推荐算法工具类"""
    
    def __init__(self):
        self.scaler = StandardScaler()
    
    def calculate_semantic_similarity(self, brief_embedding: List[float], blogger_embeddings: List[List[float]]) -> List[float]:
        """计算语义相似度"""
        try:
            if not brief_embedding or not blogger_embeddings:
                return []
            
            # 转换为numpy数组
            brief_vec = np.array(brief_embedding).reshape(1, -1)
            blogger_vecs = np.array(blogger_embeddings)
            
            # 计算余弦相似度
            similarities = cosine_similarity(brief_vec, blogger_vecs)[0]
            
            return similarities.tolist()
        except Exception as e:
            logger.error(f"计算语义相似度失败: {e}")
            return [0.0] * len(blogger_embeddings)
    
    def calculate_feature_scores(self, bloggers: List[Dict[str, Any]], brief_requirements: Dict[str, Any]) -> List[Dict[str, float]]:
        """计算特征分数"""
        scores = []
        
        for blogger in bloggers:
            blogger_scores = {
                'follower_score': self._calculate_follower_score(blogger.get('followers_count', 0), brief_requirements),
                'engagement_score': self._calculate_engagement_score(blogger.get('avg_engagement_rate', 0)),
                'quality_score': blogger.get('quality_score', 0) / 100.0,  # 归一化到0-1
                'tag_match_score': self._calculate_tag_match_score(blogger.get('tags', []), brief_requirements.get('preferred_tags', [])),
                'city_match_score': self._calculate_city_match_score(blogger.get('city'), brief_requirements.get('target_cities', [])),
                'cooperation_score': self._calculate_cooperation_score(blogger.get('cooperation_types', []), brief_requirements.get('cooperation_types', [])),
                'price_score': self._calculate_price_score(blogger.get('avg_price', 0), brief_requirements.get('budget_range', {}))
            }
            scores.append(blogger_scores)
        
        return scores
    
    def calculate_final_scores(self, semantic_similarities: List[float], feature_scores: List[Dict[str, float]], weights: Dict[str, float] = None) -> List[float]:
        """计算最终推荐分数"""
        if not weights:
            weights = {
                'semantic': 0.3,
                'follower': 0.15,
                'engagement': 0.2,
                'quality': 0.15,
                'tag_match': 0.1,
                'city_match': 0.05,
                'cooperation': 0.03,
                'price': 0.02
            }
        
        final_scores = []
        
        for i, (semantic_sim, features) in enumerate(zip(semantic_similarities, feature_scores)):
            score = (
                semantic_sim * weights['semantic'] +
                features['follower_score'] * weights['follower'] +
                features['engagement_score'] * weights['engagement'] +
                features['quality_score'] * weights['quality'] +
                features['tag_match_score'] * weights['tag_match'] +
                features['city_match_score'] * weights['city_match'] +
                features['cooperation_score'] * weights['cooperation'] +
                features['price_score'] * weights['price']
            )
            final_scores.append(score)
        
        return final_scores
    
    def apply_diversity_filter(self, bloggers: List[Dict[str, Any]], scores: List[float], diversity_factor: float = 0.1) -> Tuple[List[Dict[str, Any]], List[float]]:
        """应用多样性过滤"""
        if len(bloggers) <= 1:
            return bloggers, scores
        
        # 按分数排序
        sorted_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        
        selected_indices = []
        selected_bloggers = []
        selected_scores = []
        
        for idx in sorted_indices:
            blogger = bloggers[idx]
            
            # 检查多样性
            if self._is_diverse_enough(blogger, selected_bloggers, diversity_factor):
                selected_indices.append(idx)
                selected_bloggers.append(blogger)
                selected_scores.append(scores[idx])
        
        return selected_bloggers, selected_scores
    
    def rerank_by_user_feedback(self, bloggers: List[Dict[str, Any]], scores: List[float], feedback_data: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[float]]:
        """根据用户反馈重新排序"""
        if not feedback_data:
            return bloggers, scores
        
        # 创建反馈映射
        feedback_map = {}
        for feedback in feedback_data:
            blogger_id = feedback.get('blogger_id')
            rating = feedback.get('rating', 0)
            feedback_map[blogger_id] = rating
        
        # 调整分数
        adjusted_scores = []
        for i, (blogger, score) in enumerate(zip(bloggers, scores)):
            blogger_id = blogger.get('id')
            if blogger_id in feedback_map:
                feedback_rating = feedback_map[blogger_id]
                # 根据反馈调整分数
                adjustment = (feedback_rating - 3) * 0.1  # 假设评分是1-5，3为中性
                adjusted_score = score + adjustment
            else:
                adjusted_score = score
            adjusted_scores.append(max(0, min(1, adjusted_score)))  # 限制在0-1范围内
        
        # 重新排序
        sorted_pairs = sorted(zip(bloggers, adjusted_scores), key=lambda x: x[1], reverse=True)
        sorted_bloggers, sorted_scores = zip(*sorted_pairs) if sorted_pairs else ([], [])
        
        return list(sorted_bloggers), list(sorted_scores)
    
    def _calculate_follower_score(self, followers_count: int, brief_requirements: Dict[str, Any]) -> float:
        """计算粉丝数分数"""
        target_range = brief_requirements.get('follower_range', {})
        min_followers = target_range.get('min', 0)
        max_followers = target_range.get('max', float('inf'))
        
        if followers_count < min_followers:
            return 0.0
        elif followers_count > max_followers:
            # 超出范围但不完全排除
            return 0.5
        else:
            # 在范围内，根据位置给分
            if max_followers == float('inf'):
                return 1.0
            else:
                range_size = max_followers - min_followers
                if range_size == 0:
                    return 1.0
                position = (followers_count - min_followers) / range_size
                return min(1.0, position)
    
    def _calculate_engagement_score(self, engagement_rate: float) -> float:
        """计算互动率分数"""
        # 互动率通常在0-20%之间，超过5%就算很好
        if engagement_rate <= 0:
            return 0.0
        elif engagement_rate >= 5.0:
            return 1.0
        else:
            return engagement_rate / 5.0
    
    def _calculate_tag_match_score(self, blogger_tags: List[str], preferred_tags: List[str]) -> float:
        """计算标签匹配分数"""
        if not preferred_tags:
            return 1.0  # 没有偏好标签时给满分
        
        if not blogger_tags:
            return 0.0
        
        blogger_tag_set = set(tag.lower() for tag in blogger_tags)
        preferred_tag_set = set(tag.lower() for tag in preferred_tags)
        
        intersection = len(blogger_tag_set.intersection(preferred_tag_set))
        return intersection / len(preferred_tag_set)
    
    def _calculate_city_match_score(self, blogger_city: str, target_cities: List[str]) -> float:
        """计算城市匹配分数"""
        if not target_cities:
            return 1.0  # 没有城市要求时给满分
        
        if not blogger_city:
            return 0.0
        
        return 1.0 if blogger_city.lower() in [city.lower() for city in target_cities] else 0.0
    
    def _calculate_cooperation_score(self, blogger_cooperation_types: List[str], required_cooperation_types: List[str]) -> float:
        """计算合作类型匹配分数"""
        if not required_cooperation_types:
            return 1.0
        
        if not blogger_cooperation_types:
            return 0.0
        
        blogger_coop_set = set(coop.lower() for coop in blogger_cooperation_types)
        required_coop_set = set(coop.lower() for coop in required_cooperation_types)
        
        intersection = len(blogger_coop_set.intersection(required_coop_set))
        return intersection / len(required_coop_set)
    
    def _calculate_price_score(self, blogger_price: float, budget_range: Dict[str, float]) -> float:
        """计算价格匹配分数"""
        if not budget_range:
            return 1.0
        
        min_budget = budget_range.get('min', 0)
        max_budget = budget_range.get('max', float('inf'))
        
        if blogger_price <= 0:
            return 0.5  # 价格未知给中等分数
        
        if blogger_price < min_budget:
            return 0.8  # 价格低于预算，可能质量不够
        elif blogger_price > max_budget:
            return 0.0  # 价格超出预算
        else:
            # 在预算范围内，价格越接近中位数分数越高
            mid_budget = (min_budget + max_budget) / 2
            distance_from_mid = abs(blogger_price - mid_budget)
            max_distance = (max_budget - min_budget) / 2
            return 1.0 - (distance_from_mid / max_distance) if max_distance > 0 else 1.0
    
    def _is_diverse_enough(self, blogger: Dict[str, Any], selected_bloggers: List[Dict[str, Any]], diversity_factor: float) -> bool:
        """检查博主是否足够多样化"""
        if not selected_bloggers:
            return True
        
        blogger_tags = set(tag.lower() for tag in blogger.get('tags', []))
        blogger_city = blogger.get('city', '').lower()
        blogger_followers = blogger.get('followers_count', 0)
        
        for selected in selected_bloggers:
            selected_tags = set(tag.lower() for tag in selected.get('tags', []))
            selected_city = selected.get('city', '').lower()
            selected_followers = selected.get('followers_count', 0)
            
            # 计算相似度
            tag_similarity = len(blogger_tags.intersection(selected_tags)) / max(len(blogger_tags.union(selected_tags)), 1)
            city_similarity = 1.0 if blogger_city == selected_city else 0.0
            
            # 粉丝数相似度
            if max(blogger_followers, selected_followers) > 0:
                follower_similarity = min(blogger_followers, selected_followers) / max(blogger_followers, selected_followers)
            else:
                follower_similarity = 1.0
            
            # 综合相似度
            overall_similarity = (tag_similarity * 0.5 + city_similarity * 0.3 + follower_similarity * 0.2)
            
            # 如果相似度太高，则不够多样化
            if overall_similarity > (1.0 - diversity_factor):
                return False
        
        return True