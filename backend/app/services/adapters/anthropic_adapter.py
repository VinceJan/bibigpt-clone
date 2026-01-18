"""
Anthropic (Claude) 适配器实现
"""
from typing import Optional, AsyncGenerator
import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.services.llm_interface import LLMInterface


class AnthropicAdapter(LLMInterface):
    """Anthropic API 适配器"""

    # 定价（美元/1K tokens）
    PRICING = {
        "claude-sonnet-4-20250514": {"input": 0.003, "output": 0.015},
        "claude-3-5-sonnet-20241022": {"input": 0.003, "output": 0.015},
        "claude-3-5-haiku-20241022": {"input": 0.0008, "output": 0.004},
    }

    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 4096,
        temperature: float = 0.3
    ):
        self.client = anthropic.AsyncAnthropic(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((anthropic.RateLimitError, anthropic.APITimeoutError))
    )
    async def chat(
        self,
        messages: list[dict],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        stream: bool = False
    ) -> str | AsyncGenerator[str, None]:
        """聊天接口"""

        # 转换消息格式
        system_message = ""
        chat_messages = []
        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                chat_messages.append({"role": msg["role"], "content": msg["content"]})

        params = {
            "model": self.model,
            "messages": chat_messages,
            "max_tokens": max_tokens or self.max_tokens,
            "temperature": temperature or self.temperature,
            "stream": stream
        }

        if system_message:
            params["system"] = system_message

        if stream:
            # 流式输出
            response = await self.client.messages.create(**params)

            async def stream_generator():
                async for event in response:
                    if event.type == "content_block_delta":
                        yield event.delta.text

            return stream_generator()
        else:
            # 非流式输出
            response = await self.client.messages.create(**params)
            return response.content[0].text

    async def get_embedding(self, text: str) -> list[float]:
        """
        Anthropic 不直接提供嵌入 API
        需要使用其他服务（如 Cohere 或 Voyage）
        这里使用简单的随机向量作为占位符
        """
        import numpy as np
        np.random.seed(hash(text) % (2**32))
        return list(np.random.rand(1536).tolist())

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """估算 API 调用成本"""
        pricing = self.PRICING.get(self.model, {"input": 0.0, "output": 0.0})
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        return input_cost + output_cost

    def get_model_info(self) -> dict:
        """获取模型信息"""
        return {
            "provider": "anthropic",
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "pricing": self.PRICING.get(self.model),
        }
