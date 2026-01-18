"""
LLM 统一接口抽象类
定义所有 LLM 提供商必须实现的标准接口
"""
from abc import ABC, abstractmethod
from typing import Optional, AsyncGenerator


class LLMInterface(ABC):
    """LLM 提供商抽象接口"""

    @abstractmethod
    async def chat(
        self,
        messages: list[dict],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        stream: bool = False
    ) -> str | AsyncGenerator[str, None]:
        """
        聊天接口

        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            max_tokens: 最大生成 token 数
            temperature: 温度参数 (0-1)
            stream: 是否流式输出

        Returns:
            非流式：返回完整响应字符串
            流式：返回异步生成器
        """
        pass

    @abstractmethod
    async def get_embedding(self, text: str) -> list[float]:
        """
        获取文本嵌入向量

        Args:
            text: 输入文本

        Returns:
            嵌入向量 (list[float])
        """
        pass

    @abstractmethod
    def estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """
        估算 API 调用成本

        Args:
            input_tokens: 输入 token 数
            output_tokens: 输出 token 数

        Returns:
            成本（美元）
        """
        pass

    @abstractmethod
    def get_model_info(self) -> dict:
        """
        获取模型信息

        Returns:
            模型信息字典
        """
        pass
