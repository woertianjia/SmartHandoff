from typing import Dict, Any
import random

class Tools:
    """模拟业务工具调用，实际对接真实 API"""
    
    @staticmethod
    async def query_order(order_id: str, user_id: str = None) -> Dict[str, Any]:
        """查询订单状态"""
        # 模拟订单查询
        statuses = ["待付款", "待发货", "已发货", "已签收", "退款中", "已退款"]
        return {
            "order_id": order_id,
            "status": random.choice(statuses),
            "amount": round(random.uniform(50, 2000), 2),
            "create_time": "2025-01-15 10:30:00",
            "tracking_number": f"SF{random.randint(1000000000, 9999999999)}" if random.random() > 0.3 else None
        }
    
    @staticmethod
    async def query_refund_status(refund_id: str) -> Dict[str, Any]:
        """查询退款进度"""
        progress = ["银行处理中", "原路返回中", "已完成"]
        return {
            "refund_id": refund_id,
            "status": random.choice(progress),
            "estimated_days": random.randint(1, 3),
            "amount": round(random.uniform(10, 500), 2)
        }
    
    @staticmethod
    async def get_user_profile(user_id: str) -> Dict[str, Any]:
        """获取用户画像"""
        return {
            "user_id": user_id,
            "member_level": random.choice(["普通", "黄金", "铂金", "钻石"]),
            "total_orders": random.randint(1, 50),
            "recent_complaints": random.randint(0, 3),
            "is_vip": random.choice([True, False])
        }
    
    @staticmethod
    async def send_coupon(user_id: str, amount: int = 5) -> Dict[str, Any]:
        """发放补偿券（高风险操作，需转人工确认）"""
        return {
            "success": True,
            "coupon_id": f"CP{random.randint(10000, 99999)}",
            "amount": amount,
            "expire_date": "2025-03-01"
        }
    
    @staticmethod
    async def get_recent_orders(user_id: str, limit: int = 3) -> list:
        """获取最近订单列表"""
        orders = []
        for i in range(min(limit, random.randint(1, 5))):
            orders.append({
                "order_id": f"ORD{random.randint(100000, 999999)}",
                "amount": round(random.uniform(50, 1000), 2),
                "status": random.choice(["已完成", "进行中", "待评价"])
            })
        return orders

tools = Tools()