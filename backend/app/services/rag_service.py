"""
RAG 服务（检索增强生成）
基于 Chroma 向量数据库的问答系统
"""
from typing import Optional, List
from app.services.llm_service import LLMService
from app.services.vector_store_service import get_vector_store
import logging

logger = logging.getLogger(__name__)


class RAGService:
    """RAG 服务类"""

    def __init__(self, provider: str = "openai"):
        self.llm_service = LLMService(provider=provider)
        self.vector_store = get_vector_store(provider=provider)

    async def ask_question(
        self,
        video_id: str,
        question: str,
        history: list[dict] = []
    ) -> dict:
        """
        回答关于视频的问题

        Args:
            video_id: 视频 ID
            question: 用户问题
            history: 聊天历史

        Returns:
            回答结果
        """
        # 检索相关文本片段
        relevant_chunks = await self.vector_store.search_similar(
            query=question,
            video_id=video_id,
            top_k=3
        )

        # 构建上下文
        context = self._build_context(relevant_chunks)

        # 构建提示
        prompt = f"""
你是一个基于视频内容回答问题的 AI 助手。

【视频内容片段】
{context}

【问题】
{question}

【对话历史】
{self._format_history(history)}

请基于上述视频内容片段准确回答问题。如果片段中没有相关信息，请明确说明。

回答要求：
1. 准确基于提供的视频内容
2. 引用相关片段（可选）
3. 如果没有相关信息，诚实告知
4. 回答要详细且有条理
"""

        response = await self.llm_service.chat([{"role": "user", "content": prompt}])

        return {
            "answer": response,
            "video_id": video_id,
            "provider": self.llm_service.provider,
            "retrieved_chunks": relevant_chunks,
            "cost": self.llm_service.estimate_cost(0, 0),
        }

    def _build_context(self, chunks: list[dict]) -> str:
        """构建上下文文本"""
        if not chunks:
            return "没有找到相关的视频内容片段。"

        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            text = chunk.get("text", "")
            metadata = chunk.get("metadata", {})
            context_parts.append(f"片段 {i}: {text}")
            if "chunk_index" in metadata:
                context_parts[-1] += f" [位置: {metadata['chunk_index']}]"

        return "\n\n".join(context_parts)

    def _format_history(self, history: list[dict]) -> str:
        """格式化聊天历史"""
        if not history:
            return ""

        formatted = "\n\n对话历史：\n"
        for msg in history:
            role = "用户" if msg.get("role") == "user" else "助手"
            formatted += f"{role}: {msg.get('content', '')}\n"
        return formatted

    async def index_video(self, video_id: str, transcript: str):
        """
        将视频字幕索引到向量数据库

        Args:
            video_id: 视频 ID
            transcript: 字幕文本
        """
        try:
            chunk_ids = await self.vector_store.index_video(
                video_id=video_id,
                transcript=transcript
            )
            logger.info(f"✅ 视频索引成功: {video_id} ({len(chunk_ids)} 个片段)")
            return {"success": True, "chunk_count": len(chunk_ids)}
        except Exception as e:
            logger.error(f"❌ 视频索引失败: {str(e)}")
            return {"success": False, "error": str(e)}

    async def search_relevant_chunks(
        self,
        video_id: str,
        question: str,
        top_k: int = 3
    ) -> list[str]:
        """
        搜索相关的文本片段

        Args:
            video_id: 视频 ID
            question: 问题
            top_k: 返回的片段数量

        Returns:
            相关文本片段列表
        """
        chunks = await self.vector_store.search_similar(
            query=question,
            video_id=video_id,
            top_k=top_k
        )
        return [chunk.get("text", "") for chunk in chunks]

    async def delete_video_index(self, video_id: str) -> bool:
        """
        删除视频的索引

        Args:
            video_id: 视频 ID

        Returns:
            是否成功
        """
        return await self.vector_store.delete_video(video_id)
