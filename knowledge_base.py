from typing import List, Tuple
import numpy as np

class KnowledgeBase:
    """模拟向量知识库，实际可替换为 Pinecone/Milvus/Qdrant"""
    
    def __init__(self):
        # 模拟 FAQ 数据 (question, answer)
        self.faqs = [
            ("如何修改密码", "您可以在设置页面点击'修改密码'，输入旧密码和新密码即可。"),
            ("忘记密码怎么办", "点击登录页的'忘记密码'，通过手机号或邮箱验证后重置。"),
            ("退款多久到账", "退款提交后，1-3个工作日内原路返回，具体以银行为准。"),
            ("怎么联系人工客服", "您可以输入'人工客服'或拨打 400-XXX-XXXX。"),
            ("优惠券怎么使用", "下单时在优惠券栏选择可用优惠券，系统自动抵扣。"),
            ("订单可以修改地址吗", "若订单未发货，可在订单详情页修改地址；已发货请联系快递。"),
            ("会员等级如何提升", "消费金额越高，会员等级越高，具体规则见会员中心。"),
        ]
        
    def search(self, query: str, top_k: int = 3) -> List[Tuple[str, str, float]]:
        """
        模拟向量检索，实际应使用 embedding + 向量数据库
        这里用简单的关键词匹配演示
        """
        query_lower = query.lower()
        results = []
        
        for q, a in self.faqs:
            # 简单的共现词匹配（模拟相似度）
            query_words = set(query_lower)
            q_words = set(q.lower())
            score = len(query_words & q_words) / max(len(query_words), 1)
            if score > 0:
                results.append((q, a, score))
        
        results.sort(key=lambda x: x[2], reverse=True)
        return results[:top_k]

# 全局实例
kb = KnowledgeBase()