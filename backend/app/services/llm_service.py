"""
LLM 服务主入口
提供统一的 LLM 调用接口，支持多提供商自动切换
"""
from typing import AsyncGenerator
from app.services.llm_interface import LLMInterface
from app.services.adapters.openai_adapter import OpenAIAdapter
from app.services.adapters.anthropic_adapter import AnthropicAdapter
from app.services.adapters.deepseek_adapter import DeepSeekAdapter
from app.core.config import settings


class LLMService:
    """LLM 服务类（外观模式）"""

    _instances: dict[str, LLMInterface] = {}

    @classmethod
    def get_adapter(cls, provider: str) -> LLMInterface:
        """获取 LLM 适配器实例（单例模式）"""
        if provider not in cls._instances:
            cls._instances[provider] = cls._create_adapter(provider)
        return cls._instances[provider]

    @classmethod
    def _create_adapter(cls, provider: str) -> LLMInterface:
        """创建 LLM 适配器实例"""
        config = settings.get_llm_config(provider)

        if not config.get("api_key"):
            raise ValueError(f"LLM 提供商 {provider} 未配置 API 密钥")

        if provider == "openai":
            return OpenAIAdapter(
                api_key=config["api_key"],
                base_url=config.get("base_url"),
                model=config.get("model", "gpt-4o"),
                max_tokens=config.get("max_tokens", 4096),
                temperature=config.get("temperature", 0.3)
            )
        elif provider == "anthropic":
            return AnthropicAdapter(
                api_key=config["api_key"],
                model=config.get("model", "claude-sonnet-4-20250514"),
                max_tokens=config.get("max_tokens", 4096),
                temperature=config.get("temperature", 0.3)
            )
        elif provider == "deepseek":
            return DeepSeekAdapter(
                api_key=config["api_key"],
                base_url=config.get("base_url", "https://api.deepseek.com/v1"),
                model=config.get("model", "deepseek-chat"),
                max_tokens=config.get("max_tokens", 4096),
                temperature=config.get("temperature", 0.3)
            )
        else:
            raise ValueError(f"不支持的 LLM 提供商: {provider}")

    def __init__(self, provider: str | None = None):
        """
        初始化 LLM 服务

        Args:
            provider: LLM 提供商（openai/anthropic/deepseek），默认使用配置中的默认提供商
        """
        self.provider = provider or settings.DEFAULT_LLM_PROVIDER
        self.adapter = self.get_adapter(self.provider)

    async def chat(
        self,
        messages: list[dict],
        max_tokens: int | None = None,
        temperature: float | None = None,
        stream: bool = False
    ) -> str | AsyncGenerator[str, None]:
        """
        聊天接口

        Args:
            messages: 消息列表
            max_tokens: 最大 token 数
            temperature: 温度
            stream: 是否流式输出

        Returns:
            响应文本
        """
        return await self.adapter.chat(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            stream=stream
        )

    async def get_embedding(self, text: str) -> list[float]:
        """获取文本嵌入向量"""
        return await self.adapter.get_embedding(text)

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """估算 API 调用成本"""
        return self.adapter.estimate_cost(input_tokens, output_tokens)

    def get_model_info(self) -> dict:
        """获取模型信息"""
        return self.adapter.get_model_info()

    def switch_provider(self, provider: str):
        """切换 LLM 提供商"""
        self.provider = provider
        self.adapter = self.get_adapter(provider)
