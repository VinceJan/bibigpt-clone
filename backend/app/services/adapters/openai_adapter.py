"""
OpenAI (GPT-4) 适配器实现
"""
from typing import Optional, AsyncGenerator
import openai
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from app.services.llm_interface import LLMInterface
from app.core.config import settings


class OpenAIAdapter(LLMInterface):
    """OpenAI API 适配器"""

    # 定价（美元/1K tokens）
    PRICING = {
        "gpt-4o": {"input": 0.005, "output": 0.015},
        "gpt-4-turbo": {"input": 0.01, "output": 0.03},
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
    }

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        model: str = "gpt-4o",
        max_tokens: int = 4096,
        temperature: float = 0.3
    ):
        self.client = openai.AsyncOpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((openai.RateLimitError, openai.APITimeoutError))
    )
    async def chat(
        self,
        messages: list[dict],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        stream: bool = False
    ) -> str | AsyncGenerator[str, None]:
        """聊天接口"""

        params = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens or self.max_tokens,
            "temperature": temperature or self.temperature,
            "stream": stream
        }

        if stream:
            # 流式输出
            response = await self.client.chat.completions.create(**params)

            async def stream_generator():
                async for chunk in response:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content

            return stream_generator()
        else:
            # 非流式输出
            response = await self.client.chat.completions.create(**params)
            return response.choices[0].message.content

    async def get_embedding(self, text: str) -> list[float]:
        """获取文本嵌入向量"""
        response = await self.client.embeddings.create(
            input=text,
            model="text-embedding-3-small"
        )
        return response.data[0].embedding

    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """估算 API 调用成本"""
        pricing = self.PRICING.get(self.model, {"input": 0.0, "output": 0.0})
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        return input_cost + output_cost

    def get_model_info(self) -> dict:
        """获取模型信息"""
        return {
            "provider": "openai",
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "pricing": self.PRICING.get(self.model),
        }
