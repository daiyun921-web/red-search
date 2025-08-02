import httpx
import json
from typing import List, Optional, Dict, Any
import asyncio
from datetime import datetime

from app.core.config import settings

class DeepSeekService:
    """DeepSeek AI服务类"""
    
    def __init__(self):
        self.api_key = settings.DEEPSEEK_API_KEY
        self.base_url = settings.DEEPSEEK_BASE_URL
        self.embedding_model = settings.DEEPSEEK_EMBEDDING_MODEL
        self.chat_model = settings.DEEPSEEK_CHAT_MODEL
        self.timeout = 30.0
    
    async def get_embedding(self, text: str) -> List[float]:
        """获取文本的向量表示"""
        if not text or not text.strip():
            raise ValueError("文本内容不能为空")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.embedding_model,
            "input": text.strip(),
            "encoding_format": "float"
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/embeddings",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                
                result = response.json()
                
                if "data" in result and len(result["data"]) > 0:
                    return result["data"][0]["embedding"]
                else:
                    raise ValueError("API返回的数据格式不正确")
                    
            except httpx.HTTPStatusError as e:
                raise Exception(f"DeepSeek API请求失败: {e.response.status_code} - {e.response.text}")
            except httpx.RequestError as e:
                raise Exception(f"DeepSeek API连接失败: {str(e)}")
            except Exception as e:
                raise Exception(f"获取向量表示失败: {str(e)}")
    
    async def chat_completion(
        self, 
        prompt: str, 
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """聊天补全API"""
        if not prompt or not prompt.strip():
            raise ValueError("提示内容不能为空")
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        messages.append({
            "role": "user",
            "content": prompt.strip()
        })
        
        payload = {
            "model": self.chat_model,
            "messages": messages,
            "temperature": temperature,
            "stream": False
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                
                result = response.json()
                
                if "choices" in result and len(result["choices"]) > 0:
                    return result["choices"][0]["message"]["content"]
                else:
                    raise ValueError("API返回的数据格式不正确")
                    
            except httpx.HTTPStatusError as e:
                raise Exception(f"DeepSeek API请求失败: {e.response.status_code} - {e.response.text}")
            except httpx.RequestError as e:
                raise Exception(f"DeepSeek API连接失败: {str(e)}")
            except Exception as e:
                raise Exception(f"聊天补全失败: {str(e)}")
    
    async def batch_get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """批量获取文本向量"""
        if not texts:
            return []
        
        # 过滤空文本
        valid_texts = [text.strip() for text in texts if text and text.strip()]
        if not valid_texts:
            return []
        
        # 分批处理，避免单次请求过大
        batch_size = 10
        all_embeddings = []
        
        for i in range(0, len(valid_texts), batch_size):
            batch_texts = valid_texts[i:i + batch_size]
            batch_embeddings = []
            
            # 并发处理批次内的文本
            tasks = [self.get_embedding(text) for text in batch_texts]
            try:
                batch_results = await asyncio.gather(*tasks, return_exceptions=True)
                
                for result in batch_results:
                    if isinstance(result, Exception):
                        # 如果某个文本处理失败，使用零向量
                        batch_embeddings.append([0.0] * 1536)  # 假设向量维度为1536
                    else:
                        batch_embeddings.append(result)
                
                all_embeddings.extend(batch_embeddings)
                
                # 添加延迟避免API限流
                if i + batch_size < len(valid_texts):
                    await asyncio.sleep(0.1)
                    
            except Exception as e:
                # 如果批次处理失败，为该批次的所有文本返回零向量
                zero_vector = [0.0] * 1536
                all_embeddings.extend([zero_vector] * len(batch_texts))
        
        return all_embeddings
    
    async def analyze_text_sentiment(self, text: str) -> Dict[str, Any]:
        """分析文本情感"""
        system_prompt = """
        你是一个专业的文本情感分析助手。请分析给定文本的情感倾向，并返回JSON格式的结果。
        
        返回格式：
        {
            "sentiment": "positive/negative/neutral",
            "confidence": 0.85,
            "emotions": ["joy", "excitement"],
            "keywords": ["关键词1", "关键词2"]
        }
        """
        
        prompt = f"请分析以下文本的情感：\n\n{text}"
        
        try:
            response = await self.chat_completion(prompt, system_prompt, temperature=0.3)
            result = json.loads(response)
            return result
        except Exception as e:
            # 返回默认结果
            return {
                "sentiment": "neutral",
                "confidence": 0.0,
                "emotions": [],
                "keywords": [],
                "error": str(e)
            }
    
    async def extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """提取文本关键词"""
        system_prompt = """
        你是一个专业的关键词提取助手。请从给定文本中提取最重要的关键词，
        返回JSON格式的关键词列表，按重要性排序。
        
        返回格式：
        {
            "keywords": ["关键词1", "关键词2", "关键词3"]
        }
        """
        
        prompt = f"请从以下文本中提取{max_keywords}个最重要的关键词：\n\n{text}"
        
        try:
            response = await self.chat_completion(prompt, system_prompt, temperature=0.3)
            result = json.loads(response)
            return result.get("keywords", [])
        except Exception as e:
            return []
    
    async def summarize_text(self, text: str, max_length: int = 200) -> str:
        """文本摘要"""
        system_prompt = f"""
        你是一个专业的文本摘要助手。请为给定文本生成简洁的摘要，
        摘要长度不超过{max_length}个字符。
        """
        
        prompt = f"请为以下文本生成摘要：\n\n{text}"
        
        try:
            response = await self.chat_completion(prompt, system_prompt, temperature=0.5)
            return response.strip()
        except Exception as e:
            return f"摘要生成失败: {str(e)}"
    
    async def classify_content(self, text: str, categories: List[str]) -> Dict[str, float]:
        """内容分类"""
        system_prompt = f"""
        你是一个专业的内容分类助手。请将给定文本分类到以下类别中，
        返回每个类别的置信度分数（0-1之间）。
        
        可选类别：{', '.join(categories)}
        
        返回格式：
        {{
            "category1": 0.85,
            "category2": 0.12,
            "category3": 0.03
        }}
        """
        
        prompt = f"请对以下文本进行分类：\n\n{text}"
        
        try:
            response = await self.chat_completion(prompt, system_prompt, temperature=0.3)
            result = json.loads(response)
            return result
        except Exception as e:
            # 返回均匀分布
            score = 1.0 / len(categories) if categories else 0.0
            return {category: score for category in categories}
    
    async def generate_tags(self, text: str, max_tags: int = 5) -> List[str]:
        """生成标签"""
        system_prompt = """
        你是一个专业的标签生成助手。请为给定文本生成相关的标签，
        标签应该简洁、准确地描述文本的主要内容和特征。
        
        返回格式：
        {
            "tags": ["标签1", "标签2", "标签3"]
        }
        """
        
        prompt = f"请为以下文本生成{max_tags}个相关标签：\n\n{text}"
        
        try:
            response = await self.chat_completion(prompt, system_prompt, temperature=0.5)
            result = json.loads(response)
            return result.get("tags", [])
        except Exception as e:
            return []
    
    async def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            # 测试embedding API
            start_time = datetime.now()
            await self.get_embedding("测试文本")
            embedding_time = (datetime.now() - start_time).total_seconds()
            
            # 测试chat API
            start_time = datetime.now()
            await self.chat_completion("你好")
            chat_time = (datetime.now() - start_time).total_seconds()
            
            return {
                "status": "healthy",
                "embedding_api": {
                    "status": "ok",
                    "response_time": embedding_time
                },
                "chat_api": {
                    "status": "ok",
                    "response_time": chat_time
                },
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }