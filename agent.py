import asyncio
from typing import Tuple, Optional
from openai import OpenAI
from config import Config
from models import Conversation, Message, ToolCall
from knowledge_base import kb
from tools import tools
from human_handoff import handoff_service

client = OpenAI(
    api_key=Config.OPENAI_API_KEY,
    base_url=Config.OPENAI_BASE_URL
)

class CustomerServiceAgent:
    
    def __init__(self):
        self.conversations = {}  # session_id -> Conversation
        self.failure_counts = {}  # session_id -> 连续失败次数
    
    async def process_message(self, session_id: str, user_message: str, user_id: str = None) -> dict:
        """处理用户消息，返回结果"""
        
        # 1. 获取或创建会话
        conv = self._get_or_create_conversation(session_id, user_id)
        conv.messages.append(Message(role="user", content=user_message))
        
        # 2. 检查触发词（情绪触发直接转人工）
        if any(word in user_message for word in Config.TRIGGER_WORDS):
            handoff_pkg = await handoff_service.generate_handoff_package(conv)
            return {
                "type": "handoff",
                "message": "正在为您转接人工客服，请稍候...",
                "handoff_package": handoff_pkg.dict(),
                "session_id": session_id
            }
        
        # 3. 知识库检索 + 工具调用决策
        kb_results = kb.search(user_message, top_k=2)
        
        # 4. LLM 决策（是否需要工具调用，还是直接回答）
        decision = await self._llm_decide(user_message, conv, kb_results)
        
        # 5. 执行工具调用（如有）
        if decision.get("need_tool"):
            tool_result = await self._execute_tool(decision["tool_name"], decision["tool_args"], user_id)
            conv.context["last_tool_result"] = tool_result
            
            # 基于工具结果生成最终回答
            final_answer = await self._generate_answer_with_tool_result(user_message, tool_result, conv)
        else:
            # 使用知识库结果生成回答
            final_answer = await self._generate_answer(user_message, kb_results, conv)
        
        # 6. 判断转人工（置信度低 或 连续失败）
        confidence = decision.get("confidence", 0.8)
        self.failure_counts[session_id] = self.failure_counts.get(session_id, 0) + 1 if confidence < 0.5 else 0
        
        if confidence < Config.CONFIDENCE_THRESHOLD or self.failure_counts[session_id] >= Config.MAX_SELF_SERVICE_RETRIES:
            handoff_pkg = await handoff_service.generate_handoff_package(conv)
            conv.messages.append(Message(role="assistant", content=final_answer))
            return {
                "type": "handoff",
                "message": final_answer + "\n\n是否需要我帮您转接人工客服？",
                "handoff_package": handoff_pkg.dict(),
                "session_id": session_id
            }
        
        # 7. 正常返回
        conv.messages.append(Message(role="assistant", content=final_answer))
        return {
            "type": "reply",
            "message": final_answer,
            "confidence": confidence,
            "session_id": session_id
        }
    
    def _get_or_create_conversation(self, session_id: str, user_id: str = None) -> Conversation:
        if session_id not in self.conversations:
            self.conversations[session_id] = Conversation(session_id=session_id, user_id=user_id)
        return self.conversations[session_id]
    
    async def _llm_decide(self, user_message: str, conv: Conversation, kb_results: list) -> dict:
        """LLM 决策：是否需要调用工具、置信度如何"""
        
        kb_text = "\n".join([f"- {q}: {a}" for q, a, _ in kb_results[:2]])
        
        prompt = f"""你是客服分流决策引擎。判断以下用户消息的处理方式。

用户消息：{user_message}

知识库匹配结果：
{kb_text or "无匹配"}

可用工具：query_order（需订单号）、query_refund_status（需退款ID）、send_coupon（高风险，需转人工）

置信度评分规则（0-1）：
- 0.9以上：知识库有明确匹配，或简单查询
- 0.6-0.8：较模糊，需要工具辅助
- 0.5以下：复杂问题、情绪化、或需人工

输出 JSON 格式：
{{"need_tool": true/false, "tool_name": "工具名", "tool_args": {{}}, "confidence": 0.8}}
如果不需要工具，tool_name 为 null。
"""
        
        response = client.chat.completions.create(
            model=Config.MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        
        import json
        return json.loads(response.choices[0].message.content)
    
    async def _execute_tool(self, tool_name: str, args: dict, user_id: str = None) -> str:
        """执行工具调用"""
        tool_method = getattr(tools, tool_name, None)
        if not tool_method:
            return f"工具 {tool_name} 不存在"
        
        try:
            if user_id and "user_id" not in args:
                args["user_id"] = user_id
            result = await tool_method(**args)
            return str(result)
        except Exception as e:
            return f"工具调用失败: {str(e)}"
    
    async def _generate_answer(self, question: str, kb_results: list, conv: Conversation) -> str:
        """生成回答（无工具调用）"""
        kb_context = "\n".join([f"参考：{a}" for _, a, _ in kb_results])
        
        history = "\n".join([f"{'用户' if m.role == 'user' else 'AI'}: {m.content}" for m in conv.messages[-5:]])
        
        prompt = f"""你是专业的客服助手，回答要友好、准确、简洁。

对话历史：
{history}

知识库参考：
{kb_context}

用户最新问题：{question}

请直接回复用户（不要复述问题，不要超过150字）："""
        
        response = client.chat.completions.create(
            model=Config.MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=200
        )
        
        return response.choices[0].message.content
    
    async def _generate_answer_with_tool_result(self, question: str, tool_result: str, conv: Conversation) -> str:
        """基于工具调用结果生成回答"""
        history = "\n".join([f"{'用户' if m.role == 'user' else 'AI'}: {m.content}" for m in conv.messages[-5:]])
        
        prompt = f"""你是客服助手。用户查询后的实时数据如下：

对话历史：
{history}

工具查询结果：{tool_result}

用户问题：{question}

请基于工具结果，直接、清晰地回答用户（不要暴露技术细节，不超过150字）："""
        
        response = client.chat.completions.create(
            model=Config.MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=200
        )
        
        return response.choices[0].message.content

# 全局 Agent 实例
agent = CustomerServiceAgent()