from typing import List, Optional
from models import Feedback
from datetime import datetime
import json
import os

class FeedbackLoop:
    """收集反馈，用于后续微调"""
    
    def __init__(self, feedback_file="feedback_log.json"):
        self.feedback_file = feedback_file
        self.feedbacks: List[Feedback] = []
        self._load()
    
    def _load(self):
        if os.path.exists(self.feedback_file):
            with open(self.feedback_file, 'r') as f:
                data = json.load(f)
                self.feedbacks = [Feedback(**item) for item in data]
    
    def _save(self):
        with open(self.feedback_file, 'w') as f:
            json.dump([fb.dict() for fb in self.feedbacks], f, indent=2, default=str)
    
    def record(self, feedback: Feedback):
        self.feedbacks.append(feedback)
        self._save()
    
    def get_weekly_stats(self) -> dict:
        """周度统计（用于改进）"""
        last_week = datetime.now().timestamp() - 7*24*3600
        recent = [fb for fb in self.feedbacks if fb.timestamp.timestamp() > last_week]
        
        total = len(recent)
        if total == 0:
            return {"error": "无数据"}
        
        ai_resolved = len([fb for fb in recent if fb.resolved_by == "ai" and not fb.human_took_over])
        human_took = len([fb for fb in recent if fb.human_took_over])
        satisfied = len([fb for fb in recent if fb.user_satisfied is True])
        
        return {
            "total_sessions": total,
            "ai_resolution_rate": round(ai_resolved / total, 2),
            "human_handoff_rate": round(human_took / total, 2),
            "satisfaction_rate": round(satisfied / total, 2) if total > 0 else 0,
            "top_feedback": [fb.improvement_suggestion for fb in recent if fb.improvement_suggestion][:5]
        }

feedback_loop = FeedbackLoop()