"""
总结相关路由
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Literal
from pydantic import BaseModel

router = APIRouter()


class SummaryRequest(BaseModel):
    """总结请求模型"""
    video_id: str
    transcript: str
    provider: Literal["openai", "anthropic", "deepseek", "custom"] = "openai"
    summary_types: list[Literal[
        "one_sentence", "outline", "mindmap", "keywords", "emoji_summary"
    ]] = ["one_sentence", "outline", "keywords"]


class SummaryResponse(BaseModel):
    """总结响应模型"""
    video_id: str
    one_sentence: Optional[str] = None
    outline: Optional[list[dict]] = None
    mindmap: Optional[str] = None
    keywords: Optional[list[str]] = None
    emoji_summary: Optional[str] = None
    provider: str
    cost: Optional[float] = None


@router.post("/generate", response_model=SummaryResponse)
async def generate_summary(request: SummaryRequest):
    """
    生成视频内容总结
    支持多种总结类型和多个 LLM 提供商
    """
    from app.services.summary_service import SummaryService
    from app.core.config import settings

    # 验证 LLM 配置
    if not settings.is_llm_configured(request.provider):
        raise HTTPException(
            status_code=400,
            detail=f"LLM 提供商 {request.provider} 未配置 API 密钥"
        )

    try:
        # 创建总结服务
        summary_service = SummaryService(provider=request.provider)

        # 生成总结
        result = await summary_service.generate_summary(
            video_id=request.video_id,
            transcript=request.transcript,
            summary_types=request.summary_types
        )

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"生成总结失败: {str(e)}"
        )


@router.get("/history")
async def get_summary_history(
    limit: int = 20,
    offset: int = 0
):
    """
    获取总结历史记录
    从 Supabase 数据库查询
    """
    from app.services.database_service import DatabaseService

    db_service = DatabaseService()
    summaries = await db_service.get_summaries(limit=limit, offset=offset)

    return {
        "total": len(summaries),
        "summaries": summaries
    }


@router.get("/{video_id}")
async def get_summary(video_id: str):
    """
    获取指定视频的总结
    """
    from app.services.database_service import DatabaseService

    db_service = DatabaseService()
    summary = await db_service.get_summary_by_video_id(video_id)

    if not summary:
        raise HTTPException(
            status_code=404,
            detail="未找到该视频的总结"
        )

    return summary


@router.delete("/{video_id}")
async def delete_summary(video_id: str):
    """
    删除指定视频的总结
    """
    from app.services.database_service import DatabaseService

    db_service = DatabaseService()
    success = await db_service.delete_summary(video_id)

    if not success:
        raise HTTPException(
            status_code=404,
            detail="未找到该视频的总结"
        )

    return {"status": "deleted", "video_id": video_id}
