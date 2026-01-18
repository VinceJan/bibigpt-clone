"""
BibiGPT Clone - 简化版主入口
视频 AI 总结和知识管理平台
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from pathlib import Path

# 简化配置
APP_NAME = "BibiGPT Clone"
APP_VERSION = "1.0.0"
DEBUG = True
HOST = "127.0.0.1"
PORT = 8000
RELOAD = True

# CORS 配置
CORS_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000"]

# 文件上传配置
UPLOAD_DIR = "uploads"
MAX_UPLOAD_SIZE = 500 * 1024 * 1024  # 500MB
ALLOWED_VIDEO_EXTENSIONS = {
    ".mp4", ".avi", ".mov", ".mkv", ".webm",
    ".mp3", ".wav", ".m4a", ".flac", ".aac"
}

# Whisper 配置
WHISPER_MODEL = "large-v3"
WHISPER_DEVICE = "cpu"
WHISPER_LANGUAGE = "zh"

# 字幕提取配置
SUBTITLE_YOUTUBE_LANGUAGES = ["zh", "en"]
SUBTITLE_BILIBILI_LANGUAGES = ["zh-CN", "en-US"]

# Chroma 向量数据库配置
CHROMA_PERSIST_DIR = "chroma_db"
CHROMA_COLLECTION_NAME = "videos"
EMBEDDING_MODEL = "text-embedding-3-small"

# 环境变量（将使用 .env 文件）
import os
import time
import uuid
import asyncio
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置 API 密钥（这些应该是可选的）
DEFAULT_LLM_PROVIDER = os.getenv("DEFAULT_LLM_PROVIDER", "deepseek")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

# API 基础 URL（可使用代理）
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1"
ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL") or "https://api.anthropic.com"
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL") or "https://api.deepseek.com/v1"

# 模型配置
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

# 15+ LLM 提供商配置
LLM_PROVIDERS_CONFIG = {
    "openai": {
        "name": "OpenAI",
        "api_key": os.getenv("OPENAI_API_KEY"),
        "base_url": os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        "model": os.getenv("OPENAI_MODEL", "gpt-4o"),
        "max_tokens": int(os.getenv("OPENAI_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("OPENAI_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "anthropic": {
        "name": "Anthropic",
        "api_key": os.getenv("ANTHROPIC_API_KEY"),
        "base_url": os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com"),
        "model": os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
        "max_tokens": int(os.getenv("ANTHROPIC_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("ANTHROPIC_TEMPERATURE", "0.3")),
        "compatible": False,  # 非 OpenAI 兼容
    },
    "deepseek": {
        "name": "DeepSeek",
        "api_key": os.getenv("DEEPSEEK_API_KEY"),
        "base_url": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"),
        "model": os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
        "max_tokens": int(os.getenv("DEEPSEEK_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("DEEPSEEK_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "groq": {
        "name": "Groq",
        "api_key": os.getenv("GROQ_API_KEY"),
        "base_url": os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1"),
        "model": os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile"),
        "max_tokens": int(os.getenv("GROQ_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("GROQ_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "together": {
        "name": "Together AI",
        "api_key": os.getenv("TOGETHER_API_KEY"),
        "base_url": os.getenv("TOGETHER_BASE_URL", "https://api.together.xyz/v1"),
        "model": os.getenv("TOGETHER_MODEL", "meta-llama/Llama-3.1-70B-Instruct-Turbo"),
        "max_tokens": int(os.getenv("TOGETHER_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("TOGETHER_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "cohere": {
        "name": "Cohere",
        "api_key": os.getenv("COHERE_API_KEY"),
        "base_url": os.getenv("COHERE_BASE_URL", "https://api.cohere.com/v1"),
        "model": os.getenv("COHERE_MODEL", "command-r-plus"),
        "max_tokens": int(os.getenv("COHERE_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("COHERE_TEMPERATURE", "0.3")),
        "compatible": False,  # 非 OpenAI 兼容
    },
    "mistral": {
        "name": "Mistral AI",
        "api_key": os.getenv("MISTRAL_API_KEY"),
        "base_url": os.getenv("MISTRAL_BASE_URL", "https://api.mistral.ai/v1"),
        "model": os.getenv("MISTRAL_MODEL", "mistral-large-latest"),
        "max_tokens": int(os.getenv("MISTRAL_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("MISTRAL_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "perplexity": {
        "name": "Perplexity AI",
        "api_key": os.getenv("PERPLEXITY_API_KEY"),
        "base_url": os.getenv("PERPLEXITY_BASE_URL", "https://api.perplexity.ai"),
        "model": os.getenv("PERPLEXITY_MODEL", "llama-3.1-sonar-small-128k-online"),
        "max_tokens": int(os.getenv("PERPLEXITY_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("PERPLEXITY_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "openrouter": {
        "name": "OpenRouter",
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "base_url": os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        "model": os.getenv("OPENROUTER_MODEL", "openai/gpt-4o"),
        "max_tokens": int(os.getenv("OPENROUTER_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("OPENROUTER_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "zhipu": {
        "name": "智谱 AI",
        "api_key": os.getenv("ZHIPU_API_KEY"),
        "base_url": os.getenv("ZHIPU_BASE_URL", "https://open.bigmodel.cn/api/paas/v4"),
        "model": os.getenv("ZHIPU_MODEL", "glm-4"),
        "max_tokens": int(os.getenv("ZHIPU_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("ZHIPU_TEMPERATURE", "0.3")),
        "compatible": False,  # 非 OpenAI 兼容
    },
    "moonshot": {
        "name": "Moonshot AI",
        "api_key": os.getenv("MOONSHOT_API_KEY"),
        "base_url": os.getenv("MOONSHOT_BASE_URL", "https://api.moonshot.cn/v1"),
        "model": os.getenv("MOONSHOT_MODEL", "moonshot-v1-8k"),
        "max_tokens": int(os.getenv("MOONSHOT_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("MOONSHOT_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "baichuan": {
        "name": "百川智能",
        "api_key": os.getenv("BAICHUAN_API_KEY"),
        "base_url": os.getenv("BAICHUAN_BASE_URL", "https://api.baichuan-ai.com/v1"),
        "model": os.getenv("BAICHUAN_MODEL", "Baichuan4"),
        "max_tokens": int(os.getenv("BAICHUAN_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("BAICHUAN_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "minimax": {
        "name": "MiniMax",
        "api_key": os.getenv("MINIMAX_API_KEY"),
        "base_url": os.getenv("MINIMAX_BASE_URL", "https://api.minimax.chat/v1"),
        "model": os.getenv("MINIMAX_MODEL", "abab6.5s-chat"),
        "max_tokens": int(os.getenv("MINIMAX_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("MINIMAX_TEMPERATURE", "0.3")),
        "compatible": False,  # 非 OpenAI 兼容
    },
    "stepfun": {
        "name": "阶跃星辰",
        "api_key": os.getenv("STEPFUN_API_KEY"),
        "base_url": os.getenv("STEPFUN_BASE_URL", "https://api.stepfun.com/v1"),
        "model": os.getenv("STEPFUN_MODEL", "step-1v-32k"),
        "max_tokens": int(os.getenv("STEPFUN_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("STEPFUN_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "siliconflow": {
        "name": "SiliconFlow",
        "api_key": os.getenv("SILICONFLOW_API_KEY"),
        "base_url": os.getenv("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1"),
        "model": os.getenv("SILICONFLOW_MODEL", "deepseek-ai/DeepSeek-V3"),
        "max_tokens": int(os.getenv("SILICONFLOW_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("SILICONFLOW_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
    "xinference": {
        "name": "Xinference (本地)",
        "api_key": os.getenv("XINFERENCE_API_KEY", "empty"),  # 本地部署通常不需要密钥
        "base_url": os.getenv("XINFERENCE_BASE_URL", "http://localhost:9997/v1"),
        "model": os.getenv("XINFERENCE_MODEL", "qwen2.5-72b-instruct"),
        "max_tokens": int(os.getenv("XINFERENCE_MAX_TOKENS", "4096")),
        "temperature": float(os.getenv("XINFERENCE_TEMPERATURE", "0.3")),
        "compatible": True,  # OpenAI 兼容
    },
}


# 运行时配置存储（从前端接收的配置）
runtime_llm_config: dict[str, dict] = {}

# 成本和速率限制
ENABLE_COST_TRACKING = True
MAX_DAILY_BUDGET = float(os.getenv("MAX_DAILY_BUDGET", "10.0"))
RATE_LIMIT_PER_MINUTE = 10


# 创建必要目录
Path(UPLOAD_DIR).mkdir(exist_ok=True)
Path(CHROMA_PERSIST_DIR).mkdir(exist_ok=True)
Path("logs").mkdir(exist_ok=True)


# 创建 FastAPI 应用
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="AI 视频总结和知识管理平台",
    docs_url="/docs" if DEBUG else None,
    redoc_url="/redoc" if DEBUG else None,
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# GZip 压缩中间件
app.add_middleware(GZipMiddleware, minimum_size=1000)


# ========== 任务管理系统 ==========
# 内存存储（简化版，生产环境应使用数据库）
tasks: dict[str, dict] = {}


def create_task(url: str, platform: str = "unknown") -> str:
    """创建新任务"""
    import uuid
    task_id = uuid.uuid4().hex[:12]

    task = {
        "id": task_id,
        "url": url,
        "platform": platform,
        "status": "pending",  # pending, processing, completed, failed
        "progress": 0,
        "created_at": int(time.time()),
        "updated_at": int(time.time()),
        "video_title": None,
        "transcript": None,
        "summary": None,
        "error": None,
    }

    tasks[task_id] = task
    return task_id


def update_task(task_id: str, updates: dict):
    """更新任务"""
    if task_id in tasks:
        tasks[task_id].update(updates)
        tasks[task_id]["updated_at"] = int(time.time())


def get_task(task_id: str) -> dict | None:
    """获取任务"""
    return tasks.get(task_id)


def get_all_tasks() -> list[dict]:
    """获取所有任务"""
    return list(tasks.values())


# 占位符路由（简化版）
@app.get("/api")
async def api_info():
    """API 信息"""
    return {
        "message": "BibiGPT Clone API",
        "version": APP_VERSION,
        "endpoints": {
            "video": "/api/video/*",
            "summary": "/api/summary/*",
            "chat": "/api/chat/*",
            "whisper": "/api/whisper/*",
            "export": "/api/export/*",
            "settings": "/api/settings/*",
        }
    }


# 健康检查
@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "app": APP_NAME,
        "version": APP_VERSION,
        "config": {
            "host": HOST,
            "port": PORT,
            "debug": DEBUG,
            "llm_provider": DEFAULT_LLM_PROVIDER,
        }
    }


# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": f"欢迎使用 {APP_NAME}！",
        "version": APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "api": "/api",
        "health": "/health",
    }


# ========== 视频处理器 ==========
from app.services.video_processor import VideoProcessor

video_processor = VideoProcessor()


# ========== 视频处理 API 端点 ==========

@app.post("/api/video/process-urls")
async def process_video_urls(request: dict):
    """处理视频 URL 列表（真实实现）"""
    urls = request.get("urls", [])
    provider = request.get("provider", DEFAULT_LLM_PROVIDER)
    task_ids = []

    for url in urls:
        # 识别平台
        platform = "unknown"
        if "bilibili.com" in url:
            platform = "bilibili"
        elif "youtube.com" in url or "youtu.be" in url:
            platform = "youtube"
        elif "tiktok.com" in url:
            platform = "tiktok"
        elif "twitter.com" in url or "x.com" in url:
            platform = "twitter"

        # 创建任务
        task_id = create_task(url, platform)
        task_ids.append(task_id)

        # 真实异步处理（调用真实的服务）
        import asyncio
        asyncio.create_task(process_video_real(task_id, url, provider))

    return {
        "success": True,
        "message": f"已创建 {len(task_ids)} 个任务",
        "task_ids": task_ids,
    }


async def process_video_real(task_id: str, url: str, provider: str):
    """真实处理视频（提取字幕 + 生成总结）"""
    try:
        # 调用真实的视频处理器
        result = await video_processor.process_video(url, provider)

        # 更新任务状态
        update_task(task_id, result)

    except Exception as e:
        # 更新任务为失败状态
        update_task(task_id, {
            "status": "failed",
            "error": str(e),
        })


@app.post("/api/video/upload")
async def upload_video_file(file: bytes, filename: str):
    """上传视频文件（简化版）"""
    import uuid
    import time

    # 生成唯一文件名
    file_ext = Path(filename).suffix.lower()
    unique_name = f"{uuid.uuid4().hex}{file_ext}"
    file_path = Path(UPLOAD_DIR) / unique_name

    # 保存文件
    try:
        with open(file_path, "wb") as f:
            f.write(file)
    except Exception as e:
        return {
            "status": "error",
            "message": f"文件保存失败: {str(e)}"
        }

    return {
        "status": "uploaded",
        "filename": unique_name,
        "size": len(file),
        "path": str(file_path),
        "message": "文件上传成功"
    }


# ========== 任务相关 API 端点 ==========

@app.get("/api/tasks")
async def get_tasks():
    """获取所有任务列表"""
    all_tasks = get_all_tasks()
    # 按创建时间倒序排列
    all_tasks.sort(key=lambda x: x.get("created_at", 0), reverse=True)
    return {
        "tasks": all_tasks,
        "total": len(all_tasks),
    }


@app.get("/api/tasks/{task_id}")
async def get_task_detail(task_id: str):
    """获取单个任务详情"""
    task = get_task(task_id)
    if not task:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="任务不存在")
    return task


@app.delete("/api/tasks/{task_id}")
async def delete_task(task_id: str):
    """删除任务"""
    if task_id in tasks:
        del tasks[task_id]
        return {"success": True, "message": "任务已删除"}
    else:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="任务不存在")


# ========== 视频处理相关 ==========

@app.post("/api/summary/generate")
async def generate_summary(
    transcript: str,
    summary_types: list[str] | None = None,
    provider: str = "deepseek"
):
    """生成视频总结（简化版）"""
    return {
        "video_id": "test_video",
        "one_sentence": "这是测试总结",
        "outline": [],
        "mindmap": "",
        "keywords": [],
        "provider": provider,
        "cost": 0.01,
    }


@app.get("/api/video/platforms")
async def get_supported_platforms():
    """获取支持的平台列表"""
    return {
        "platforms": [
            {
                "name": "YouTube",
                "id": "youtube",
                "url_pattern": "youtube.com|youtu.be",
                "subtitle_support": "automatic"
            },
            {
                "name": "Bilibili",
                "id": "bilibili",
                "url_pattern": "bilibili.com",
                "subtitle_support": "manual + automatic"
            },
            {
                "name": "TikTok",
                "id": "tiktok",
                "url_pattern": "tiktok.com",
                "subtitle_support": "manual"
            },
            {
                "name": "Twitter (X)",
                "id": "twitter",
                "url_pattern": "twitter.com|x.com",
                "subtitle_support": "whisper only"
            }
        ]
    }


@app.get("/api/settings/llm")
async def get_llm_settings():
    """获取 LLM 设置（支持 15+ 提供商）"""
    # 合并环境变量配置和运行时配置
    providers_config = {}
    for provider_id, config in LLM_PROVIDERS_CONFIG.items():
        # 如果有运行时配置，优先使用运行时配置
        if provider_id in runtime_llm_config:
            provider_config = runtime_llm_config[provider_id]
        else:
            provider_config = config

        providers_config[provider_id] = {
            "configured": bool(provider_config.get("api_key")),
            "name": provider_config["name"],
            "model": provider_config["model"],
            "base_url": provider_config["base_url"],
            "max_tokens": provider_config["max_tokens"],
            "temperature": provider_config["temperature"],
            "compatible": provider_config["compatible"],
        }

    return {
        "providers": providers_config,
        "default_provider": DEFAULT_LLM_PROVIDER,
    }


@app.post("/api/settings/llm")
async def save_llm_settings(settings: dict):
    """保存 LLM 设置到运行时配置和 .env 文件"""
    global DEFAULT_LLM_PROVIDER, runtime_llm_config

    try:
        # 提取配置数据
        api_keys = settings.get("apiKeys", {})
        base_urls = settings.get("baseUrls", {})
        models = settings.get("models", {})
        max_tokens = settings.get("maxTokens", {})
        temperature = settings.get("temperature", {})
        new_default_provider = settings.get("defaultProvider", DEFAULT_LLM_PROVIDER)

        # 更新运行时配置
        for provider_id, config in LLM_PROVIDERS_CONFIG.items():
            runtime_llm_config[provider_id] = {
                "name": config["name"],
                "api_key": api_keys.get(provider_id, config.get("api_key")),
                "base_url": base_urls.get(provider_id, config.get("base_url")),
                "model": models.get(provider_id, config.get("model")),
                "max_tokens": max_tokens.get(provider_id, config.get("max_tokens", 4096)),
                "temperature": temperature.get(provider_id, config.get("temperature", 0.3)),
                "compatible": config["compatible"],
            }

        # 更新默认提供商
        DEFAULT_LLM_PROVIDER = new_default_provider

        # 保存到 .env 文件
        env_lines = []
        env_file_path = Path(".env")

        # 读取现有 .env 文件
        if env_file_path.exists():
            with open(env_file_path, "r", encoding="utf-8") as f:
                existing_lines = f.readlines()

            # 保留非 LLM 相关的配置
            for line in existing_lines:
                if line.strip() and not line.startswith(("OPENAI_", "ANTHROPIC_", "DEEPSEEK_",
                                                          "GROQ_", "TOGETHER_", "COHERE_",
                                                          "MISTRAL_", "PERPLEXITY_", "OPENROUTER_",
                                                          "ZHIPU_", "MOONSHOT_", "BAICHUAN_",
                                                          "MINIMAX_", "STEPFUN_", "SILICONFLOW_",
                                                          "XINFERENCE_", "DEFAULT_LLM_")):
                    env_lines.append(line)

        # 添加新的 LLM 配置
        env_lines.append(f"\n# LLM 配置 - BibiGPT Clone\n")
        env_lines.append(f"DEFAULT_LLM_PROVIDER={new_default_provider}\n")

        # 添加各提供商配置
        provider_env_map = {
            "openai": "OPENAI",
            "anthropic": "ANTHROPIC",
            "deepseek": "DEEPSEEK",
            "groq": "GROQ",
            "together": "TOGETHER",
            "cohere": "COHERE",
            "mistral": "MISTRAL",
            "perplexity": "PERPLEXITY",
            "openrouter": "OPENROUTER",
            "zhipu": "ZHIPU",
            "moonshot": "MOONSHOT",
            "baichuan": "BAICHUAN",
            "minimax": "MINIMAX",
            "stepfun": "STEPFUN",
            "siliconflow": "SILICONFLOW",
            "xinference": "XINFERENCE",
        }

        for provider_id, env_prefix in provider_env_map.items():
            if provider_id in runtime_llm_config:
                config = runtime_llm_config[provider_id]
                if config.get("api_key"):
                    env_lines.append(f"{env_prefix}_API_KEY={config['api_key']}\n")
                if config.get("base_url") and config["base_url"] != LLM_PROVIDERS_CONFIG[provider_id]["base_url"]:
                    env_lines.append(f"{env_prefix}_BASE_URL={config['base_url']}\n")
                if config.get("model") and config["model"] != LLM_PROVIDERS_CONFIG[provider_id]["model"]:
                    env_lines.append(f"{env_prefix}_MODEL={config['model']}\n")
                if config.get("max_tokens") != LLM_PROVIDERS_CONFIG[provider_id]["max_tokens"]:
                    env_lines.append(f"{env_prefix}_MAX_TOKENS={config['max_tokens']}\n")
                if config.get("temperature") != LLM_PROVIDERS_CONFIG[provider_id]["temperature"]:
                    env_lines.append(f"{env_prefix}_TEMPERATURE={config['temperature']}\n")

        # 写入 .env 文件
        with open(env_file_path, "w", encoding="utf-8") as f:
            f.writelines(env_lines)

        return {
            "success": True,
            "message": "LLM 配置已保存",
            "default_provider": DEFAULT_LLM_PROVIDER,
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"保存配置失败: {str(e)}",
        }


@app.post("/api/settings/test-llm")
async def test_llm_connection(test_config: dict):
    """测试 LLM 连接（真实实现）"""
    provider = test_config.get("provider")
    api_key = test_config.get("apiKey")
    base_url = test_config.get("baseUrl")

    if not provider:
        return {
            "success": False,
            "message": "提供商参数缺失"
        }

    # 使用真实的视频处理器测试连接
    result = await video_processor.test_connection(provider, api_key, base_url)

    return result


@app.get("/api/settings/general")
async def get_general_settings():
    """获取通用设置（简化版）"""
    return {
        "default_llm_provider": DEFAULT_LLM_PROVIDER,
        "enable_cost_tracking": ENABLE_COST_TRACKING,
        "max_daily_budget": MAX_DAILY_BUDGET,
        "rate_limit_per_minute": RATE_LIMIT_PER_MINUTE,
        "whisper_model": WHISPER_MODEL,
        "embedding_model": EMBEDDING_MODEL,
    }


@app.get("/api/export/templates")
async def get_export_templates():
    """获取导出模板"""
    return {
        "templates": [
            {
                "id": "default",
                "name": "默认模板",
                "format": "markdown",
                "description": "包含所有总结要素的标准模板"
            },
            {
                "id": "minimal",
                "name": "精简模板",
                "format": "markdown",
                "description": "仅包含核心观点的精简版本"
            },
            {
                "id": "academic",
                "name": "学术模板",
                "format": "markdown",
                "description": "适合学术研究和论文引用的格式"
            },
        ]
    }


@app.get("/api/whisper/models")
async def get_whisper_models():
    """获取可用的 Whisper 模型列表"""
    models = [
        {
            "name": "tiny",
            "size": "39 MB",
            "speed": "~32x",
            "accuracy": "低",
            "description": "最快速度，适合快速测试"
        },
        {
            "name": "base",
            "size": "74 MB",
            "speed": "~16x",
            "accuracy": "中低",
            "description": "速度较快，适合日常使用"
        },
        {
            "name": "small",
            "size": "244 MB",
            "speed": "~6x",
            "accuracy": "中",
            "description": "平衡速度和准确率"
        },
        {
            "name": "medium",
            "size": "769 MB",
            "speed": "~2x",
            "accuracy": "中高",
            "description": "准确率较高"
        },
        {
            "name": "large",
            "size": "1550 MB",
            "speed": "1x",
            "accuracy": "高",
            "description": "最高准确率（V1）"
        },
        {
            "name": "large-v2",
            "size": "1550 MB",
            "speed": "1x",
            "accuracy": "高",
            "description": "最高准确率（V2）"
        },
        {
            "name": "large-v3",
            "size": "1550 MB",
            "speed": "1x",
            "accuracy": "最高",
            "description": "最新版本，最佳准确率（推荐）"
        }
    ]

    return {
        "models": models,
        "current": WHISPER_MODEL
    }


# 启动服务器
if __name__ == "__main__":
    import uvicorn

    print("=" * 60)
    print(f"  {APP_NAME} - 开发服务器")
    print("=" * 60)
    print()
    print(f"  [+] 服务器地址: http://{HOST}:{PORT}")
    print(f"  [+] API 文档: http://{HOST}:{PORT}/docs")
    print(f"  [+] 健康检查: http://{HOST}:{PORT}/health")
    print()
    print("=" * 60)

    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=RELOAD,
        log_level="info",
    )


# ========== 字幕下载端点 ==========

@app.get("/api/video/subtitle/{task_id}")
async def download_subtitle(task_id: str, format: str = "srt"):
    """下载字幕文件（支持多种格式）"""
    from fastapi import HTTPException

    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    transcript = task.get("transcript")
    if not transcript:
        raise HTTPException(status_code=404, detail="该任务没有字幕")

    # 生成文件名
    video_id = task.get("video_id", task_id)
    timestamp = int(task.get("created_at", 0))

    # 支持的字幕格式
    formats_map = {
        "srt": "srt",
        "txt": "txt",
        "vtt": "vtt",
        "json": "json",
    }

    if format not in formats_map:
        raise HTTPException(status_code=400, detail=f"不支持的字幕格式: {format}")

    # 生成字幕内容
    if format == "json":
        # JSON 格式：返回原始字幕数据
        import json
        content = json.dumps({
            "video_id": video_id,
            "transcript": transcript,
            "format": "json",
            "timestamp": timestamp,
        }, ensure_ascii=False, indent=2)
        media_type = "application/json"
        filename = f"subtitle_{video_id[:8]}_{timestamp}.json"

    elif format == "srt":
        # SRT 字幕格式
        content = convert_to_srt(transcript)
        media_type = "text/plain"
        filename = f"subtitle_{video_id[:8]}_{timestamp}.srt"

    elif format == "vtt":
        # VTT 字幕格式
        content = convert_to_vtt(transcript)
        media_type = "text/vtt"
        filename = f"subtitle_{video_id[:8]}_{timestamp}.vtt"

    else:  # txt 格式
        content = transcript
        media_type = "text/plain"
        filename = f"subtitle_{video_id[:8]}_{timestamp}.txt"

    # 返回文件
    from fastapi.responses import Response

    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )


def convert_to_srt(text: str) -> str:
    """转换文本为 SRT 字幕格式"""
    lines = text.split('\n')
    srt_content = []

    for i, line in enumerate(lines, start=1):
        if line.strip():  # 只为非空行添加时间戳
            start_time = format_srt_time((i - 1) * 5)  # 每5秒一行
            end_time = format_srt_time(i * 5)
            srt_content.append(f"{i}\n{start_time} --> {end_time}\n{line}")

    return '\n\n'.join(srt_content)


def format_srt_time(seconds: int) -> str:
    """格式化为 SRT 时间戳 (00:00:00,000)"""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d},{secs:03d},000"


def convert_to_vtt(text: str) -> str:
    """转换文本为 VTT 字幕格式"""
    lines = text.split('\n')
    vtt_content = ["WEBVTT\n\n"]

    for i, line in enumerate(lines, start=1):
        if line.strip():  # 只为非空行添加时间戳
            start_time = format_vtt_time((i - 1) * 5)  # 每5秒一行
            end_time = format_vtt_time(i * 5)
            vtt_content.append(f"{i}\n{start_time} --> {end_time}\n{line}\n")

    vtt_content.append("")
    return '\n'.join(vtt_content)


def format_vtt_time(seconds: int) -> str:
    """格式化为 VTT 时间戳 (00:00:00.000)"""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}.{secs:03d}000"
