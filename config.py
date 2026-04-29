import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # LLM 配置（兼容 OpenAI API）
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your-api-key")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")
    
    # 服务配置
    PORT = int(os.getenv("PORT", 8000))
    
    # 转人工阈值
    CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", 0.7))
    MAX_SELF_SERVICE_RETRIES = int(os.getenv("MAX_SELF_SERVICE_RETRIES", 2))
    
    # 情绪触发词（直接转人工）
    TRIGGER_WORDS = ["人工客服", "投诉", "转人工", "找你们领导", "我要投诉"]