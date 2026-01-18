"""
配置管理模块
支持环境变量和多个 LLM 提供商的 API 密钥管理
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, Literal
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置类"""

    # 应用基础配置
    APP_NAME: str = "BibiGPT Clone"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # 服务器配置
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

    # OpenAI API 配置
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o"
    OPENAI_MAX_TOKENS: int = 4096
    OPENAI_TEMPERATURE: float = 0.3

    # Anthropic (Claude) API 配置
    ANTHROPIC_API_KEY: Optional[str] = None
    ANTHROPIC_MODEL: str = "claude-sonnet-4-20250514"
    ANTHROPIC_MAX_TOKENS: int = 4096
    ANTHROPIC_TEMPERATURE: float = 0.3

    # DeepSeek API 配置
    DEEPSEEK_API_KEY: Optional[str] = None
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com/v1"
    DEEPSEEK_MODEL: str = "deepseek-chat"
    DEEPSEEK_MAX_TOKENS: int = 4096
    DEEPSEEK_TEMPERATURE: float = 0.3

    # Groq API 配置
    GROQ_API_KEY: Optional[str] = None
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    GROQ_MODEL: str = "llama-3.1-70b-versatile"
    GROQ_MAX_TOKENS: int = 4096
    GROQ_TEMPERATURE: float = 0.3

    # Together AI 配置
    TOGETHER_API_KEY: Optional[str] = None
    TOGETHER_BASE_URL: str = "https://api.together.xyz/v1"
    TOGETHER_MODEL: str = "meta-llama/Llama-3.1-70B-Instruct-Turbo"
    TOGETHER_MAX_TOKENS: int = 4096
    TOGETHER_TEMPERATURE: float = 0.3

    # Cohere 配置
    COHERE_API_KEY: Optional[str] = None
    COHERE_BASE_URL: str = "https://api.cohere.com/v1"
    COHERE_MODEL: str = "command-r-plus"
    COHERE_MAX_TOKENS: int = 4096
    COHERE_TEMPERATURE: float = 0.3

    # Mistral AI 配置
    MISTRAL_API_KEY: Optional[str] = None
    MISTRAL_BASE_URL: str = "https://api.mistral.ai/v1"
    MISTRAL_MODEL: str = "mistral-large-latest"
    MISTRAL_MAX_TOKENS: int = 4096
    MISTRAL_TEMPERATURE: float = 0.3

    # Perplexity AI 配置
    PERPLEXITY_API_KEY: Optional[str] = None
    PERPLEXITY_BASE_URL: str = "https://api.perplexity.ai"
    PERPLEXITY_MODEL: str = "llama-3.1-sonar-small-128k-online"
    PERPLEXITY_MAX_TOKENS: int = 4096
    PERPLEXITY_TEMPERATURE: float = 0.3

    # OpenRouter 配置
    OPENROUTER_API_KEY: Optional[str] = None
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_MODEL: str = "openai/gpt-4o"
    OPENROUTER_MAX_TOKENS: int = 4096
    OPENROUTER_TEMPERATURE: float = 0.3

    # 智谱 AI 配置
    ZHIPU_API_KEY: Optional[str] = None
    ZHIPU_BASE_URL: str = "https://open.bigmodel.cn/api/paas/v4"
    ZHIPU_MODEL: str = "glm-4"
    ZHIPU_MAX_TOKENS: int = 4096
    ZHIPU_TEMPERATURE: float = 0.3

    # Moonshot AI 配置
    MOONSHOT_API_KEY: Optional[str] = None
    MOONSHOT_BASE_URL: str = "https://api.moonshot.cn/v1"
    MOONSHOT_MODEL: str = "moonshot-v1-8k"
    MOONSHOT_MAX_TOKENS: int = 4096
    MOONSHOT_TEMPERATURE: float = 0.3

    # 百川智能配置
    BAICHUAN_API_KEY: Optional[str] = None
    BAICHUAN_BASE_URL: str = "https://api.baichuan-ai.com/v1"
    BAICHUAN_MODEL: str = "Baichuan4"
    BAICHUAN_MAX_TOKENS: int = 4096
    BAICHUAN_TEMPERATURE: float = 0.3

    # MiniMax 配置
    MINIMAX_API_KEY: Optional[str] = None
    MINIMAX_BASE_URL: str = "https://api.minimax.chat/v1"
    MINIMAX_MODEL: str = "abab6.5s-chat"
    MINIMAX_MAX_TOKENS: int = 4096
    MINIMAX_TEMPERATURE: float = 0.3

    # 阶跃星辰配置
    STEPFUN_API_KEY: Optional[str] = None
    STEPFUN_BASE_URL: str = "https://api.stepfun.com/v1"
    STEPFUN_MODEL: str = "step-1v-32k"
    STEPFUN_MAX_TOKENS: int = 4096
    STEPFUN_TEMPERATURE: float = 0.3

    # SiliconFlow 配置
    SILICONFLOW_API_KEY: Optional[str] = None
    SILICONFLOW_BASE_URL: str = "https://api.siliconflow.cn/v1"
    SILICONFLOW_MODEL: str = "deepseek-ai/DeepSeek-V3"
    SILICONFLOW_MAX_TOKENS: int = 4096
    SILICONFLOW_TEMPERATURE: float = 0.3

    # Xinference (本地) 配置
    XINFERENCE_API_KEY: Optional[str] = "empty"
    XINFERENCE_BASE_URL: str = "http://localhost:9997/v1"
    XINFERENCE_MODEL: str = "qwen2.5-72b-instruct"
    XINFERENCE_MAX_TOKENS: int = 4096
    XINFERENCE_TEMPERATURE: float = 0.3

    # 默认 LLM 提供商（支持所有 16+ 提供商）
    DEFAULT_LLM_PROVIDER: str = "deepseek"

    # Whisper 配置
    WHISPER_MODEL: str = "large-v3"
    WHISPER_DEVICE: str = "cpu"  # 或 "cuda"
    WHISPER_LANGUAGE: str = "zh"

    # 字幕提取配置
    SUBTITLE_YOUTUBE_LANGUAGES: list[str] = ["zh", "en"]
    SUBTITLE_BILIBILI_LANGUAGES: list[str] = ["zh-CN", "en-US"]

    # Chroma 向量数据库配置
    CHROMA_PERSIST_DIR: str = "chroma_db"
    CHROMA_COLLECTION_NAME: str = "videos"
    EMBEDDING_MODEL: str = "text-embedding-3-small"  # OpenAI embedding 模型

    # Supabase 配置
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None

    # Redis 配置（可选，用于缓存）
    REDIS_URL: Optional[str] = None
    CACHE_TTL: int = 3600  # 缓存过期时间（秒）

    # 速率限制配置
    RATE_LIMIT_PER_MINUTE: int = 10

    # 成本追踪配置
    ENABLE_COST_TRACKING: bool = True
    MAX_DAILY_BUDGET: float = 10.0  # 美元

    # 重试配置
    MAX_RETRIES: int = 3
    RETRY_DELAY: float = 1.0
    RETRY_BACKOFF_MULTIPLIER: float = 2.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    def get_llm_config(self, provider: str) -> dict:
        """获取指定 LLM 提供商的配置"""
        configs = {
            "openai": {
                "api_key": self.OPENAI_API_KEY,
                "base_url": self.OPENAI_BASE_URL,
                "model": self.OPENAI_MODEL,
                "max_tokens": self.OPENAI_MAX_TOKENS,
                "temperature": self.OPENAI_TEMPERATURE,
            },
            "anthropic": {
                "api_key": self.ANTHROPIC_API_KEY,
                "base_url": self.ANTHROPIC_BASE_URL,
                "model": self.ANTHROPIC_MODEL,
                "max_tokens": self.ANTHROPIC_MAX_TOKENS,
                "temperature": self.ANTHROPIC_TEMPERATURE,
            },
            "deepseek": {
                "api_key": self.DEEPSEEK_API_KEY,
                "base_url": self.DEEPSEEK_BASE_URL,
                "model": self.DEEPSEEK_MODEL,
                "max_tokens": self.DEEPSEEK_MAX_TOKENS,
                "temperature": self.DEEPSEEK_TEMPERATURE,
            },
            "groq": {
                "api_key": self.GROQ_API_KEY,
                "base_url": self.GROQ_BASE_URL,
                "model": self.GROQ_MODEL,
                "max_tokens": self.GROQ_MAX_TOKENS,
                "temperature": self.GROQ_TEMPERATURE,
            },
            "together": {
                "api_key": self.TOGETHER_API_KEY,
                "base_url": self.TOGETHER_BASE_URL,
                "model": self.TOGETHER_MODEL,
                "max_tokens": self.TOGETHER_MAX_TOKENS,
                "temperature": self.TOGETHER_TEMPERATURE,
            },
            "cohere": {
                "api_key": self.COHERE_API_KEY,
                "base_url": self.COHERE_BASE_URL,
                "model": self.COHERE_MODEL,
                "max_tokens": self.COHERE_MAX_TOKENS,
                "temperature": self.COHERE_TEMPERATURE,
            },
            "mistral": {
                "api_key": self.MISTRAL_API_KEY,
                "base_url": self.MISTRAL_BASE_URL,
                "model": self.MISTRAL_MODEL,
                "max_tokens": self.MISTRAL_MAX_TOKENS,
                "temperature": self.MISTRAL_TEMPERATURE,
            },
            "perplexity": {
                "api_key": self.PERPLEXITY_API_KEY,
                "base_url": self.PERPLEXITY_BASE_URL,
                "model": self.PERPLEXITY_MODEL,
                "max_tokens": self.PERPLEXITY_MAX_TOKENS,
                "temperature": self.PERPLEXITY_TEMPERATURE,
            },
            "openrouter": {
                "api_key": self.OPENROUTER_API_KEY,
                "base_url": self.OPENROUTER_BASE_URL,
                "model": self.OPENROUTER_MODEL,
                "max_tokens": self.OPENROUTER_MAX_TOKENS,
                "temperature": self.OPENROUTER_TEMPERATURE,
            },
            "zhipu": {
                "api_key": self.ZHIPU_API_KEY,
                "base_url": self.ZHIPU_BASE_URL,
                "model": self.ZHIPU_MODEL,
                "max_tokens": self.ZHIPU_MAX_TOKENS,
                "temperature": self.ZHIPU_TEMPERATURE,
            },
            "moonshot": {
                "api_key": self.MOONSHOT_API_KEY,
                "base_url": self.MOONSHOT_BASE_URL,
                "model": self.MOONSHOT_MODEL,
                "max_tokens": self.MOONSHOT_MAX_TOKENS,
                "temperature": self.MOONSHOT_TEMPERATURE,
            },
            "baichuan": {
                "api_key": self.BAICHUAN_API_KEY,
                "base_url": self.BAICHUAN_BASE_URL,
                "model": self.BAICHUAN_MODEL,
                "max_tokens": self.BAICHUAN_MAX_TOKENS,
                "temperature": self.BAICHUAN_TEMPERATURE,
            },
            "minimax": {
                "api_key": self.MINIMAX_API_KEY,
                "base_url": self.MINIMAX_BASE_URL,
                "model": self.MINIMAX_MODEL,
                "max_tokens": self.MINIMAX_MAX_TOKENS,
                "temperature": self.MINIMAX_TEMPERATURE,
            },
            "stepfun": {
                "api_key": self.STEPFUN_API_KEY,
                "base_url": self.STEPFUN_BASE_URL,
                "model": self.STEPFUN_MODEL,
                "max_tokens": self.STEPFUN_MAX_TOKENS,
                "temperature": self.STEPFUN_TEMPERATURE,
            },
            "siliconflow": {
                "api_key": self.SILICONFLOW_API_KEY,
                "base_url": self.SILICONFLOW_BASE_URL,
                "model": self.SILICONFLOW_MODEL,
                "max_tokens": self.SILICONFLOW_MAX_TOKENS,
                "temperature": self.SILICONFLOW_TEMPERATURE,
            },
            "xinference": {
                "api_key": self.XINFERENCE_API_KEY,
                "base_url": self.XINFERENCE_BASE_URL,
                "model": self.XINFERENCE_MODEL,
                "max_tokens": self.XINFERENCE_MAX_TOKENS,
                "temperature": self.XINFERENCE_TEMPERATURE,
            },
        }
        return configs.get(provider, {})

    def is_llm_configured(self, provider: str) -> bool:
        """检查 LLM 提供商是否已配置 API 密钥"""
        config = self.get_llm_config(provider)
        return bool(config.get("api_key"))


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()


# 全局配置实例
settings = get_settings()
