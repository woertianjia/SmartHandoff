from typing import List, Dict, Any
from openai import OpenAI
from config import Config
from models import Conversation, HandoffPackage, Message

client = OpenAI(
    api_key=Config.OPENAI_API_KEY,
    base_url=Config.OPENAI_BASE_URL
)

class HumanHandoffService:
    
    @staticmethod
    async def generate_handoff_package(conv: Conversation) -> HandoffPackage:
        """生成转人工数据包"""
        
        # 1. 生成会话摘要
        summary = await HumanHandoffService._generate_summary(conv)
        
        # 2. 预测用户意图
        intent = await HumanHandoffService._predict_intent(conv)
        
        # 3. 生成建议回复草稿（3条）
        suggested_replies = await HumanHandoffService._generate_suggested_replies(conv, intent)
        
        # 4. 预取用户上下文（从工具层获取）
        from tools import tools
        user_context = {}
        if conv.user_id:
            profile = await tools.get_user_profile(conv.user_id)
            recent_orders = await tools.get_recent_orders(conv.user_id, 3)
            user_context = {
                "user_profile": profile,
                "recent_orders": recent_orders
            }
        
        # 5. 最近5条消息
        recent_msgs = [
            {"role": m.role, "content": m.content[:200]}
            for m in conv.messages[-5:]
        ]
        
        return HandoffPackage(
            session_id=conv.session_id,
            user_id=conv.user_id,
            conversation_summary=summary,
            user_context=user_context,
            suggested_replies=suggested_replies,
            predicted_intent=intent,
            recent_messages=recent_msgs
        )
    
    @staticmethod
    async def _generate_summary(conv: Conversation) -> str:
        """生成会话摘要（200字以内）"""
        # 构建对话历史
        history = "\n".join([
            f"{'用户' if m.role == 'user' else '客服AI'}: {m.content}" 
            for m in conv.messages[-10:]  # 最近10轮
        ])
        
        prompt = f"""请将以下客服对话压缩成200字以内的摘要，重点包括：
1. 用户的核心问题
2. AI 已尝试的解决方式
3. 为什么需要转人工

对话：
{history}

摘要："""
        
        response = client.chat.completions.create(
            model=Config.MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=300
        )
        
        return response.choices[0].message.content
    
    @staticmethod
    async def _predict_intent(conv: Conversation) -> str:
        """预测用户真实意图"""
        last_msg = conv.messages[-1].content
        
        prompt = f"""用户最后一条消息是："{last_msg}"

结合对话历史（如有），判断用户最可能的真实意图（单选）：
- 退款/售后问题
- 订单查询/物流
- 账号/密码问题
- 投诉/情绪发泄
- 功能咨询
- 其他

只输出意图名称。"""
        
        response = client.chat.completions.create(
            model=Config.MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=20
        )
        
        return response.choices[0].message.content.strip()
    
    @staticmethod
    async def _generate_suggested_replies(conv: Conversation, intent: str) -> List[str]:
        """生成3条给人工客服的建议回复"""
        history = "\n".join([
            f"{'用户' if m.role == 'user' else 'AI'}: {m.content}"
            for m in conv.messages[-6:]
        ])
        
        prompt = f"""你是资深客服主管。根据以下对话，为即将接手的人工客服生成3条建议回复（每条不超过60字）。

对话：
{history}

用户意图：{intent}

建议回复（每条一行）："""
        
        response = client.chat.completions.create(
            model=Config.MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=200
        )
        
        content = response.choices[0].message.content
        # 按行分割，取前3条
        lines = [l.strip() for l in content.split('\n') if l.strip()]
        return lines[:3]

handoff_service = HumanHandoffService()