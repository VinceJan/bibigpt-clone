"""
总结服务
生成多种类型的视频总结
"""
import json
from typing import Optional, Literal
from app.services.llm_service import LLMService


class SummaryService:
    """总结服务类"""

    def __init__(self, provider: str = "openai"):
        self.llm_service = LLMService(provider=provider)

    async def generate_summary(
        self,
        video_id: str,
        transcript: str,
        summary_types: list[Literal[
            "one_sentence", "outline", "mindmap", "keywords", "emoji_summary"
        ]]
    ) -> dict:
        """
        生成视频总结

        Args:
            video_id: 视频 ID
            transcript: 字幕文本
            summary_types: 要生成的总结类型列表

        Returns:
            总结结果字典
        """
        result = {
            "video_id": video_id,
            "provider": self.llm_service.provider,
        }

        # 生成一句话总结
        if "one_sentence" in summary_types:
            result["one_sentence"] = await self._generate_one_sentence(transcript)

        # 生成大纲
        if "outline" in summary_types:
            result["outline"] = await self._generate_outline(transcript)

        # 生成思维导图
        if "mindmap" in summary_types:
            result["mindmap"] = await self._generate_mindmap(transcript)

        # 提取关键词
        if "keywords" in summary_types:
            result["keywords"] = await self._extract_keywords(transcript)

        # 生成 Emoji 摘要
        if "emoji_summary" in summary_types:
            result["emoji_summary"] = await self._generate_emoji_summary(transcript)

        # 计算成本
        cost = self.llm_service.estimate_cost(0, 0)  # 简化版本
        result["cost"] = cost

        return result

    async def _generate_one_sentence(self, transcript: str) -> str:
        """生成一句话总结"""
        prompt = f"""
请用一句话总结以下视频的核心内容：

{transcript[:2000]}

要求：
- 简洁明了，不超过 50 字
- 抓住核心观点
- 使用中文
"""
        response = await self.llm_service.chat([{"role": "user", "content": prompt}])
        return response.strip()

    async def _generate_outline(self, transcript: str) -> list[dict]:
        """生成大纲笔记"""
        prompt = f"""
请为以下视频内容生成层级化的大纲笔记：

{transcript[:3000]}

要求：
- 最多 3 层深度
- 使用 JSON 格式返回
- 格式示例：
{{
  "sections": [
    {{"title": "主题1", "points": ["要点1", "要点2"]}},
    {{"title": "主题2", "points": ["要点1", "要点2", {{"subpoints": ["子要点"]}}]}}
  ]
}}
"""
        response = await self.llm_service.chat([{"role": "user", "content": prompt}])

        try:
            # 尝试解析 JSON
            # 移除可能的 markdown 代码块标记
            response = response.replace("```json", "").replace("```", "").strip()
            return json.loads(response)
        except:
            # 解析失败，返回简单的文本格式
            return [{"title": "总结", "points": [response]}]

    async def _generate_mindmap(self, transcript: str) -> str:
        """生成 Mermaid 格式的思维导图"""
        prompt = f"""
请为以下视频内容生成 Mermaid 格式的思维导图：

{transcript[:3000]}

要求：
- 使用最新的 Mermaid mindmap 语法
- 结构清晰，最多 3 层深度
- 节点名称简洁（中文）
- 直接输出 Mermaid 代码，不要其他说明

示例格式：
```mermaid
mindmap
  root((主题))
    分支1
      子分支1.1
    分支2
      子分支2.1
```
"""
        response = await self.llm_service.chat([{"role": "user", "content": prompt}])

        # 提取 Mermaid 代码块
        if "```mermaid" in response:
            start = response.find("```mermaid") + 11
            end = response.find("```", start)
            return response[start:end].strip()
        elif "mindmap" in response:
            return response.strip()
        else:
            # 如果没有生成正确的格式，返回一个简单的占位符
            return f"""mindmap
  root((视频总结))
    核心观点
      主要内容
    关键要点
      次要内容"""

    async def _extract_keywords(self, transcript: str) -> list[str]:
        """提取关键词"""
        prompt = f"""
请从以下视频内容中提取 5-10 个关键词：

{transcript[:2000]}

要求：
- 关键词应代表核心概念
- 使用 JSON 数组格式返回
- 示例：["关键词1", "关键词2", "关键词3"]
"""
        response = await self.llm_service.chat([{"role": "user", "content": prompt}])

        try:
            # 尝试解析 JSON 数组
            response = response.replace("```json", "").replace("```", "").strip()
            keywords = json.loads(response)
            if isinstance(keywords, list):
                return keywords
        except:
            pass

        # 解析失败，尝试按逗号分割
        if "[" in response:
            start = response.find("[") + 1
            end = response.find("]")
            response = response[start:end]
        keywords = [k.strip().strip('"\'') for k in response.split(",") if k.strip()]
        return keywords[:10]

    async def _generate_emoji_summary(self, transcript: str) -> str:
        """生成 Emoji 摘要"""
        prompt = f"""
请用 Emoji 增强的方式总结以下视频内容：

{transcript[:1500]}

要求：
- 每个要点前添加相关的 Emoji
- 使用简洁的列表格式
- 示例：
🎯 核心观点：...
📚 主要内容：...
💡 关键要点：...
"""
        response = await self.llm_service.chat([{"role": "user", "content": prompt}])
        return response.strip()
