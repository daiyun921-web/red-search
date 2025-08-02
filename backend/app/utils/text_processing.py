import re
import jieba
import string
from typing import List, Dict, Set, Optional, Tuple
from collections import Counter
import unicodedata

class TextProcessor:
    """文本处理工具类"""
    
    def __init__(self):
        # 停用词列表
        self.stop_words = self._load_stop_words()
        
        # 常用标点符号
        self.punctuation = set(string.punctuation + '，。！？；：「」『』（）【】《》""''…—·')
        
        # 初始化jieba
        jieba.initialize()
    
    def clean_text(self, text: str) -> str:
        """清理文本"""
        if not text:
            return ""
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符（保留中文、英文、数字和基本标点）
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s，。！？；：「」『』（）【】《》""''…—·]', '', text)
        
        # 统一引号
        text = text.replace('"', '"').replace('"', '"')
        text = text.replace(''', "'").replace(''', "'")
        
        return text.strip()
    
    def tokenize(self, text: str) -> List[str]:
        """分词"""
        if not text:
            return []
        
        # 清理文本
        clean_text = self.clean_text(text)
        
        # 使用jieba分词
        tokens = list(jieba.cut(clean_text))
        
        # 过滤空字符串和标点符号
        tokens = [token.strip() for token in tokens if token.strip() and token not in self.punctuation]
        
        return tokens
    
    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """去除停用词"""
        return [token for token in tokens if token.lower() not in self.stop_words]
    
    def extract_keywords(self, text: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """提取关键词"""
        if not text:
            return []
        
        # 分词并去除停用词
        tokens = self.tokenize(text)
        tokens = self.remove_stopwords(tokens)
        
        # 计算词频
        word_freq = Counter(tokens)
        
        # 返回前top_k个关键词
        return word_freq.most_common(top_k)
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度（基于词汇重叠）"""
        if not text1 or not text2:
            return 0.0
        
        # 分词
        tokens1 = set(self.tokenize(text1))
        tokens2 = set(self.tokenize(text2))
        
        # 计算Jaccard相似度
        intersection = len(tokens1.intersection(tokens2))
        union = len(tokens1.union(tokens2))
        
        return intersection / union if union > 0 else 0.0
    
    def normalize_text(self, text: str) -> str:
        """文本标准化"""
        if not text:
            return ""
        
        # Unicode标准化
        text = unicodedata.normalize('NFKC', text)
        
        # 转换为小写
        text = text.lower()
        
        # 清理文本
        text = self.clean_text(text)
        
        return text
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """简单的实体识别（基于规则）"""
        entities = {
            'emails': [],
            'urls': [],
            'phones': [],
            'numbers': []
        }
        
        if not text:
            return entities
        
        # 邮箱
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        entities['emails'] = re.findall(email_pattern, text)
        
        # URL
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        entities['urls'] = re.findall(url_pattern, text)
        
        # 电话号码（简单模式）
        phone_pattern = r'\b(?:\+?86)?1[3-9]\d{9}\b'
        entities['phones'] = re.findall(phone_pattern, text)
        
        # 数字
        number_pattern = r'\b\d+(?:\.\d+)?\b'
        entities['numbers'] = re.findall(number_pattern, text)
        
        return entities
    
    def _load_stop_words(self) -> Set[str]:
        """加载停用词"""
        # 基础中文停用词
        stop_words = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那', '他', '她', '它', '们', '这个', '那个', '什么', '怎么', '为什么', '哪里', '谁', '多少', '几', '第一', '第二', '可以', '应该', '能够', '必须', '需要', '想要', '希望', '觉得', '认为', '知道', '明白', '理解', '记得', '忘记', '喜欢', '讨厌', '爱', '恨'
        }
        
        # 英文停用词
        english_stop_words = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from', 'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the', 'to', 'was', 'will', 'with', 'the', 'this', 'but', 'they', 'have', 'had', 'what', 'said', 'each', 'which', 'she', 'do', 'how', 'their', 'if', 'up', 'out', 'many', 'then', 'them', 'these', 'so', 'some', 'her', 'would', 'make', 'like', 'into', 'him', 'time', 'two', 'more', 'go', 'no', 'way', 'could', 'my', 'than', 'first', 'been', 'call', 'who', 'oil', 'sit', 'now', 'find', 'down', 'day', 'did', 'get', 'come', 'made', 'may', 'part'
        }
        
        return stop_words.union(english_stop_words)