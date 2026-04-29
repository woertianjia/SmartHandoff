markdown
# HandoffPro

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-0.104+-green.svg" alt="FastAPI">
  <img src="https://img.shields.io/badge/OpenAI-1.3+-orange.svg" alt="OpenAI">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
</p>

<p align="center">
  <b>AI 客服 + 智能转人工闭环系统</b><br>
  AI 先跑一圈，人工直接收尾
</p>

---

## 📖 简介

**HandoffPro** 是一个生产级的 AI 客服 Agent 系统。它能够：

- ✅ 自动回答常见问题（基于知识库检索）
- ✅ 调用业务工具自助办理（订单查询、退款进度等）
- ✅ 智能判断何时需要转人工（置信度阈值 + 触发词检测）
- ✅ 转人工前自动准备完整上下文（会话摘要、用户画像、建议回复草稿）
- ✅ 收集反馈，持续优化（闭环学习）

**核心理念**：AI 处理 80% 的常规问题，人工专注解决 20% 的复杂问题，且接手时已经掌握全部上下文。

---

## 🎯 解决的问题

| 角色 | 痛点 | HandoffPro 的解法 |
|------|------|-------------------|
| 用户 | 排队久、被机器人当皮球踢 | AI 秒回 80% 问题，转人工时不用重复描述 |
| 客服 | 重复回答、信息缺失、培训难 | AI 拦截常规问题，预取上下文，生成建议回复 |
| 公司 | 成本高、效率低、数据不回流 | 日均成本 <$2，人工处理时长缩短 50%+ |

---

## 🏗️ 系统架构
用户 → FastAPI → Agent
↓
┌─────┴─────┐
↓ ↓
知识库检索 工具调用
(RAG) (订单/退款)
↓ ↓
└─────┬─────┘
↓
置信度判断
↓
┌───────────┴───────────┐
↓ ↓
置信度高 置信度低
直接回复 转人工预处理
↓
┌─────┴─────┐
↓ ↓
会话摘要 用户画像
意图预测 建议回复
↓ ↓
└─────┬─────┘
↓
人工客服接手

text

---

## 📁 项目结构
handoffpro/
├── main.py # FastAPI 服务入口
├── agent.py # Agent 核心逻辑
├── tools.py # 工具调用（订单、退款、用户画像）
├── human_handoff.py # 转人工处理（摘要、意图、建议回复）
├── feedback.py # 闭环反馈收集
├── knowledge_base.py # 知识库检索（可替换为向量数据库）
├── models.py # Pydantic 数据模型
├── config.py # 配置文件
├── requirements.txt # Python 依赖
└── README.md # 项目文档

text

---

## 🚀 快速开始

### 前置要求

- Python 3.10 或更高版本
- OpenAI API Key（或兼容的 API 服务）

### 安装步骤

```bash
# 1. 克隆仓库
git clone https://github.com/yourusername/handoffpro.git
cd handoffpro

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置环境变量
export OPENAI_API_KEY="sk-xxx"
export OPENAI_BASE_URL="https://api.openai.com/v1"  # 可选

# 4. 启动服务
python main.py
服务默认运行在 http://localhost:8000

📡 API 接口
1. 发送消息
bash
POST /chat
Content-Type: application/json

{
  "session_id": "session_001",
  "message": "忘记密码怎么办",
  "user_id": "user_123"
}
响应示例（正常回复）：

json
{
  "type": "reply",
  "message": "您可以在登录页点击'忘记密码'，通过手机号验证后重置密码。",
  "session_id": "session_001",
  "confidence": 0.92
}
响应示例（转人工）：

json
{
  "type": "handoff",
  "message": "是否需要我帮您转接人工客服？",
  "session_id": "session_001",
  "handoff_package": {
    "conversation_summary": "用户询问退款进度，已告知1-3个工作日...",
    "user_context": {"member_level": "黄金", "total_orders": 23},
    "suggested_replies": ["很抱歉让您久等了...", "我帮您查询一下..."],
    "predicted_intent": "退款/售后问题"
  }
}
2. 提交反馈
bash
POST /feedback
Content-Type: application/json

{
  "session_id": "session_001",
  "resolved_by": "human",
  "user_satisfied": true,
  "human_took_over": true,
  "human_notes": "用户满意，已退款"
}
3. 获取统计数据
bash
GET /stats
响应：

json
{
  "total_sessions": 1250,
  "ai_resolution_rate": 0.78,
  "human_handoff_rate": 0.22,
  "satisfaction_rate": 0.89
}
4. 健康检查
bash
GET /health
🔧 配置说明
编辑 config.py 或设置环境变量：

变量	默认值	说明
OPENAI_API_KEY	-	OpenAI API 密钥
OPENAI_BASE_URL	https://api.openai.com/v1	API 端点（支持代理）
MODEL_NAME	gpt-4o-mini	使用的模型
CONFIDENCE_THRESHOLD	0.7	转人工置信度阈值
MAX_SELF_SERVICE_RETRIES	2	AI 最大重试次数
🧩 扩展指南
添加新工具
在 tools.py 中添加方法：

python
@staticmethod
async def your_new_tool(param1: str, param2: int) -> dict:
    """你的工具描述"""
    # 调用真实 API 或业务逻辑
    return {"result": "success", "data": ...}
Agent 会自动识别并调用 your_new_tool。

替换知识库
将 knowledge_base.py 中的模拟检索替换为真实向量数据库：

python
# 示例：使用 Pinecone
import pinecone
pinecone.init(api_key="xxx")
index = pinecone.Index("faq")

def search(self, query: str, top_k: int):
    embedding = get_embedding(query)
Docker镜像+Docker-comply
可视化监控面板（格拉瓦纳）
返回index.query（嵌入，top_k=top_k）进口松果#示例：

可视化监控面板（Grafana）你喜欢：pydanic主动学习*****************：OpenAI API(you you OpenAI promote)
欢迎提交发出拉请求集成主流向量数据库（Pinecone/Milvus/Qdrant）🤝 贡献支持多轮工具调用链
麻省理工学院许可证指标*****************************************************************************************************************************************************************************************************
    summary=summary,
    user_id=conv.user_id,
    suggested_replies=suggested_replies
)
handoff_package.ticket_id = ticket_id
📊 性能指标（示例）
指标 优化前 优化后 提升
自助解决率 60% 82% +37%
人工平均处理时长 8 分钟 3.5 分钟 -56%
用户重复提问率 35% 15% -57%
客服日均处理量 120 单 210 单 +75%
🛠️ 技术栈
框架:FastAPI

法学硕士：OpenAI API（兼容任意 OpenAI you）

异步：asyncio

数据验证：pydanic

📝 路线图
支持多轮工具调用链

集成主流向量数据库（Pinecone/Milvus/Qdrant）

框架:FastAPI

主动学习*******法学硕士：OpenAI API（你喜欢OpenAI吗）

Docker镜像+Docker-compose异步：asyncio

可视化监控面板（Grafana）数据验证：pydanic

🤝 贡献📝 路线图
欢迎提交发出拉请求支持多轮工具调用链

许可证集成主流向量数据库（Pinecone/Milvus/Qdrant）
麻省理工学院许可证客服实时副驾驶（WebSocket）
