from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime

class Message(BaseModel):
    role: str  # user, assistant, system, human
    content: str
    timestamp: datetime = datetime.now()

class Conversation(BaseModel):
    session_id: str
    user_id: Optional[str] = None
    messages: List[Message] = []
    context: Dict[str, Any] = {}  # 存储用户订单等上下文
    
class ToolCall(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    result: Optional[str] = None

class HandoffPackage(BaseModel):
    """转人工时传递的数据包"""
    session_id: str
    user_id: Optional[str]
    conversation_summary: str  # 会话摘要（200字以内）
    user_context: Dict[str, Any]  # 用户画像、订单等
    suggested_replies: List[str]  # 给人工的建议回复
    predicted_intent: str  # 预测的用户真实意图
    recent_messages: List[Dict[str, str]]  # 最近5条消息
    
class Feedback(BaseModel):
    session_id: str
    resolved_by: str  # "ai" or "human"
    user_satisfied: Optional[bool] = None
    human_took_over: bool = False
    human_notes: Optional[str] = None
    improvement_suggestion: Optional[str] = None