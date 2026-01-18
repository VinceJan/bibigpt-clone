"""
DeepSeek 适配器实现（兼容 OpenAI API）
"""
from typing import Optional, AsyncGenerator
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from app.services.adapters.openai_adapter import OpenAIAdapter

from app.services.llm_interface import LLMInterface


class DeepSeekAdapter(OpenAIAdapter):
    """
    DeepSeek 适配器
    DeepSeek API 兼容 OpenAI API，所以可以直接继承 OpenAI 适配器
    """

    # 定价（美元/1K tokens）
    PRICING = {
        "deepseek-chat": {"input": 0.001, "output": 0.002},
        "deepseek-coder": {"input": 0.001, "output": 0.002},
    }

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.deepseek.com/v1",
        model: str = "deepseek-chat",
        max_tokens: int = 4096,
        temperature: float = 0.3
    ):
        # 调用父类初始化
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            model=model,
            max_tokens=max_tokens,
            temperature=temperature
        )

    def get_model_info(self) -> dict:
        """获取模型信息"""
        return {
            "provider": "deepseek",
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "pricing": self.PRICING.get(self.model),
        }
