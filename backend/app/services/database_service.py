"""
数据库服务
使用 Supabase 进行数据持久化
"""
from typing import Optional
from supabase import create_client, Client


class DatabaseService:
    """数据库服务类"""

    _instance: Optional[Client] = None

    def __init__(self):
        if self._instance is None:
            self._instance = create_client(
                "https://placeholder.supabase.co",  # 占位符
                "eyJ..."  # 占位符
            )
        self.client = self._instance

    async def get_summaries(self, limit: int = 20, offset: int = 0):
        """获取总结列表"""
        # 简化版本：返回空列表
        return []

    async def get_summary_by_video_id(self, video_id: str):
        """根据视频 ID 获取总结"""
        # 简化版本：返回 None
        return None

    async def save_summary(self, video_id: str, summary_data: dict):
        """保存总结"""
        # 简化版本：不保存
        pass

    async def delete_summary(self, video_id: str):
        """删除总结"""
        # 简化版本：返回 False
        return False

    async def get_chat_history(self, video_id: str, limit: int = 50):
        """获取聊天历史"""
        return []

    async def clear_chat_history(self, video_id: str):
        """清除聊天历史"""
        return False

    async def get_cost_stats(self):
        """获取成本统计"""
        return {
            "total_cost": 0.0,
            "daily_cost": 0.0,
            "request_count": 0,
        }
