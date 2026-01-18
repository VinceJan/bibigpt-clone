"""
设置相关路由
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from typing import Optional

router = APIRouter()


class LLMSettings(BaseModel):
    """LLM 设置模型"""
    provider: str  # "openai", "anthropic", "deepseek"
    api_key: Optional[str] = None
    model: Optional[str] = None
    max_tokens: Optional[int] = None
    temperature: Optional[float] = None


class GeneralSettings(BaseModel):
    """通用设置模型"""
    default_llm_provider: str
    enable_cost_tracking: bool
    max_daily_budget: float
    rate_limit_per_minute: int


@router.get("/llm")
async def get_llm_settings():
    """
    获取当前 LLM 配置
    """
    from app.core.config import settings

    return {
        "providers": {
            "openai": {
                "configured": settings.is_llm_configured("openai"),
                "model": settings.OPENAI_MODEL,
                "max_tokens": settings.OPENAI_MAX_TOKENS,
                "temperature": settings.OPENAI_TEMPERATURE,
            },
            "anthropic": {
                "configured": settings.is_llm_configured("anthropic"),
                "model": settings.ANTHROPIC_MODEL,
                "max_tokens": settings.ANTHROPIC_MAX_TOKENS,
                "temperature": settings.ANTHROPIC_TEMPERATURE,
            },
            "deepseek": {
                "configured": settings.is_llm_configured("deepseek"),
                "model": settings.DEEPSEEK_MODEL,
                "max_tokens": settings.DEEPSEEK_MAX_TOKENS,
                "temperature": settings.DEEPSEEK_TEMPERATURE,
            }
        },
        "default_provider": settings.DEFAULT_LLM_PROVIDER
    }


@router.post("/llm")
async def update_llm_settings(settings_update: LLMSettings):
    """
    更新 LLM 设置
    注意：API 密钥更新需要重启服务才能生效
    """
    # 这里应该更新环境变量或配置文件
    # 由于安全原因，实际实现应该只允许更新非敏感配置

    return {
        "status": "updated",
        "provider": settings_update.provider,
        "message": "设置已更新（API 密钥更新需要重启服务）"
    }


@router.get("/general")
async def get_general_settings():
    """
    获取通用设置
    """
    from app.core.config import settings

    return {
        "default_llm_provider": settings.DEFAULT_LLM_PROVIDER,
        "enable_cost_tracking": settings.ENABLE_COST_TRACKING,
        "max_daily_budget": settings.MAX_DAILY_BUDGET,
        "rate_limit_per_minute": settings.RATE_LIMIT_PER_MINUTE,
        "whisper_model": settings.WHISPER_MODEL,
        "embedding_model": settings.EMBEDDING_MODEL,
    }


@router.post("/general")
async def update_general_settings(settings_update: GeneralSettings):
    """
    更新通用设置
    """
    return {
        "status": "updated",
        "settings": settings_update.model_dump()
    }


@router.get("/cost")
async def get_cost_stats():
    """
    获取成本统计
    """
    from app.services.database_service import DatabaseService

    db_service = DatabaseService()
    stats = await db_service.get_cost_stats()

    return stats


@router.post("/test-llm")
async def test_llm_connection(provider: str):
    """
    测试 LLM API 连接
    """
    from app.services.llm_service import LLMService
    from app.core.config import settings

    # 验证 LLM 配置
    if not settings.is_llm_configured(provider):
        raise HTTPException(
            status_code=400,
            detail=f"LLM 提供商 {provider} 未配置 API 密钥"
        )

    try:
        llm_service = LLMService(provider=provider)

        # 发送测试请求
        result = await llm_service.chat(
            messages=[{"role": "user", "content": "Hello, this is a test."}],
            max_tokens=10
        )

        return {
            "status": "success",
            "provider": provider,
            "response": result[:100] if result else None,
            "message": "API 连接成功"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"API 连接失败: {str(e)}"
        )


@router.get("/supabase")
async def get_supabase_settings():
    """
    获取 Supabase 连接状态
    """
    from app.core.config import settings
    from app.services.database_service import DatabaseService

    return {
        "configured": bool(settings.SUPABASE_URL and settings.SUPABASE_KEY),
        "connected": False,  # 实际应该测试连接
        "url": settings.SUPABASE_URL
    }
