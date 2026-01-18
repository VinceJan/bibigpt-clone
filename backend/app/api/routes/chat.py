"""
聊天相关路由（RAG 问答系统）
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
from pydantic import BaseModel
import json

router = APIRouter()


class ChatMessage(BaseModel):
    """聊天消息模型"""
    role: str  # "user" 或 "assistant"
    content: str


class ChatRequest(BaseModel):
    """聊天请求模型"""
    video_id: str
    message: str
    history: Optional[list[ChatMessage]] = []
    provider: str = "openai"


class ChatResponse(BaseModel):
    """聊天响应模型"""
    answer: str
    video_id: str
    provider: str
    cost: Optional[float] = None


@router.post("/ask", response_model=ChatResponse)
async def ask_question(request: ChatRequest):
    """
    基于视频内容的 AI 问答（RAG 系统）
    """
    from app.services.rag_service import RAGService
    from app.core.config import settings

    # 验证 LLM 配置
    if not settings.is_llm_configured(request.provider):
        raise HTTPException(
            status_code=400,
            detail=f"LLM 提供商 {request.provider} 未配置 API 密钥"
        )

    try:
        # 创建 RAG 服务
        rag_service = RAGService(provider=request.provider)

        # 生成回答
        history = request.history if request.history is not None else []
        result = await rag_service.ask_question(
            video_id=request.video_id,
            question=request.message,
            history=[msg.model_dump() for msg in history]
        )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"生成回答失败: {str(e)}"
        )


@router.get("/history/{video_id}")
async def get_chat_history(video_id: str, limit: int = 50):
    """
    获取指定视频的聊天历史
    """
    from app.services.database_service import DatabaseService

    db_service = DatabaseService()
    history = await db_service.get_chat_history(video_id, limit=limit)

    return {
        "video_id": video_id,
        "messages": history,
        "total": len(history)
    }


@router.delete("/history/{video_id}")
async def clear_chat_history(video_id: str):
    """
    清除指定视频的聊天历史
    """
    from app.services.database_service import DatabaseService

    db_service = DatabaseService()
    success = await db_service.clear_chat_history(video_id)

    return {
        "status": "cleared",
        "video_id": video_id,
        "success": success
    }


@router.get("/stream")
async def stream_chat_answer(video_id: str, question: str):
    """
    流式输出聊天答案（SSE）
    """
    from fastapi.responses import StreamingResponse
    import asyncio

    async def generate_stream():
        """生成流式响应"""
        words = ["这是", "一个", "流式", "响应", "示例"]
        for i, word in enumerate(words):
            data = json.dumps({
                "chunk": word,
                "index": i,
                "video_id": video_id
            })
            yield f"data: {data}\n\n"
            await asyncio.sleep(0.1)

    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )
