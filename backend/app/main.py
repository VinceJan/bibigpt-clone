"""
BibiGPT Clone - 主应用入口
视频 AI 总结和知识管理平台
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

# 尝试简化导入
try:
    from pathlib import Path
except ImportError:
    Path = str

# 简化配置 - 直接使用字典而不是 pydantic
class Settings:
    """应用配置类（简化版）"""
    APP_NAME: str = "BibiGPT Clone"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    RELOAD: bool = True

    # CORS 配置
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # 文件上传配置
    MAX_UPLOAD_SIZE: int = 500 * 1024 * 1024  # 500MB
    UPLOAD_DIR: str = "uploads"
    ALLOWED_VIDEO_EXTENSIONS: set[str] = {
        ".mp4", ".avi", ".mov", ".mkv", ".webm",
        ".mp3", ".wav", ".m4a", ".flac", ".aac"
    }

    # Whisper 配置
    WHISPER_MODEL: str = "large-v3"
    WHISPER_DEVICE: str = "cpu"
    WHISPER_LANGUAGE: str = "zh"

    # 字幕提取配置
    SUBTITLE_YOUTUBE_LANGUAGES: list[str] = ["zh", "en"]
    SUBTITLE_BILIBILI_LANGUAGES: list[str] = ["zh-CN", "en-US"]

    # Chroma 向量数据库配置
    CHROMA_PERSIST_DIR: str = "chroma_db"
    CHROMA_COLLECTION_NAME: str = "videos"

    # LLM 配置
    # 注意：这些需要用户在 .env 文件中配置
    DEFAULT_LLM_PROVIDER: str = "deepseek"  # 默认使用 DeepSeek（性价比最高）

# 全局配置实例
settings = Settings()

# 设置日志
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# 创建必要目录
Path(settings.UPLOAD_DIR).mkdir(exist_ok=True)
Path(settings.CHROMA_PERSIST_DIR).mkdir(exist_ok=True)
Path("logs").mkdir(exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info(f"🚀 启动 {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"📂 上传目录: {settings.UPLOAD_DIR}")
    logger.info(f"🗄️ Chroma 数据库: {settings.CHROMA_PERSIST_DIR}")

    # 检查 LLM 配置
    # 注意：这里只是提示，实际密钥从环境变量读取
    logger.info(f"🤖 默认 LLM 提供商: {settings.DEFAULT_LLM_PROVIDER}")

    yield

    # 关闭时执行
    logger.info("🛑 应用关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI 视频总结和知识管理平台",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GZip 压缩中间件
app.add_middleware(GZipMiddleware, minimum_size=1000)


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理器"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "服务器内部错误",
            "detail": str(exc) if settings.DEBUG else "请联系管理员",
        }
    )


# 健康检查
@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "config": {
            "host": settings.HOST,
            "port": settings.PORT,
            "debug": settings.DEBUG,
        }
    }


# 注册路由
# 注意：这里暂时简化，直接导入模块
try:
    from app.api.routes import video, summary, chat, export, settings as settings_routes
    app.include_router(video.router, prefix="/video", tags=["视频"])
    app.include_router(summary.router, prefix="/summary", tags=["总结"])
    app.include_router(chat.router, prefix="/chat", tags=["对话"])
    app.include_router(export.router, prefix="/export", tags=["导出"])
    app.include_router(settings_routes.router, prefix="/settings", tags=["设置"])

    logger.info("✅ API 路由已注册")
except Exception as e:
    logger.warning(f"⚠️ API 路由导入失败: {str(e)}")
    logger.info("ℹ️ 将使用简化版 API")


# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": f"欢迎使用 {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "status": "healthy",
        "docs": "/docs" if settings.DEBUG else "文档已禁用",
        "api": "/api",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn

    logger.info("=" * 60)
    logger.info(f"  {settings.APP_NAME} - 开发服务器")
    logger.info("=" * 60)
    logger.info(f"  📡 地址: http://{settings.HOST}:{settings.PORT}")
    logger.info(f"  📖 API 文档: http://{settings.HOST}:{settings.PORT}/docs")
    logger.info("=" * 60)
    logger.info()

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.RELOAD,
        log_level="info",
    )
