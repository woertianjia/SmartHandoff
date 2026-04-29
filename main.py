from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
from agent import agent
from feedback import feedback_loop
from models import Feedback

app = FastAPI(title="AI客服+转人工闭环系统")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    session_id: str
    message: str
    user_id: Optional[str] = None

class ChatResponse(BaseModel):
    type: str  # reply or handoff
    message: str
    session_id: str
    handoff_package: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None

class FeedbackRequest(BaseModel):
    session_id: str
    resolved_by: str  # ai or human
    user_satisfied: Optional[bool] = None
    human_took_over: bool = False
    human_notes: Optional[str] = None
    improvement_suggestion: Optional[str] = None

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """客服对话接口"""
    try:
        result = await agent.process_message(
            session_id=request.session_id,
            user_message=request.message,
            user_id=request.user_id
        )
        return ChatResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/feedback")
async def submit_feedback(request: FeedbackRequest):
    """收集反馈（由前端或人工客服调用）"""
    feedback = Feedback(
        session_id=request.session_id,
        resolved_by=request.resolved_by,
        user_satisfied=request.user_satisfied,
        human_took_over=request.human_took_over,
        human_notes=request.human_notes,
        improvement_suggestion=request.improvement_suggestion
    )
    feedback_loop.record(feedback)
    return {"status": "ok", "message": "反馈已记录"}

@app.get("/stats")
async def get_stats():
    """获取周度统计数据"""
    return feedback_loop.get_weekly_stats()

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    from config import Config
    uvicorn.run(app, host="0.0.0.0", port=Config.PORT)