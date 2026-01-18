"""
API 路由聚合模块
"""
from fastapi import APIRouter

from app.api.routes import (
    video,
    summary,
    chat,
    export,
    settings as settings_routes,
    whisper,
)

# 创建主路由
api_router = APIRouter()

# 注册子路由
api_router.include_router(video.router, prefix="/video", tags=["视频"])
api_router.include_router(summary.router, prefix="/summary", tags=["总结"])
api_router.include_router(chat.router, prefix="/chat", tags=["对话"])
api_router.include_router(export.router, prefix="/export", tags=["导出"])
api_router.include_router(settings_routes.router, prefix="/settings", tags=["设置"])
api_router.include_router(whisper.router, prefix="/whisper", tags=["Whisper ASR"])
