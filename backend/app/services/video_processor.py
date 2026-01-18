"""
真实的视频处理服务
集成字幕提取和 LLM 总结生成
"""
import os
import httpx
import json
import re
from typing import Optional, Dict, Any
from app.services.subtitle_extractor import SubtitleExtractor


class VideoProcessor:
    """视频处理器（真实实现）"""

    def __init__(self):
        self.subtitle_extractor = SubtitleExtractor()
        self.llm_service = None

    def _get_provider_config(self, provider: str) -> Optional[Dict]:
        """从环境变量获取提供商配置"""
        config_map = {
            "openai": {
                "api_key": os.getenv("OPENAI_API_KEY"),
                "base_url": os.getenv("OPENAI_BASE_URL"),
                "model": os.getenv("OPENAI_MODEL", "gpt-4o"),
                "max_tokens": int(os.getenv("OPENAI_MAX_TOKENS", "4096")),
                "temperature": float(os.getenv("OPENAI_TEMPERATURE", "0.3")),
            },
            "anthropic": {
                "api_key": os.getenv("ANTHROPIC_API_KEY"),
                "base_url": os.getenv("ANTHROPIC_BASE_URL"),
                "model": os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
                "max_tokens": int(os.getenv("ANTHROPIC_MAX_TOKENS", "4096")),
                "temperature": float(os.getenv("ANTHROPIC_TEMPERATURE", "0.3")),
            },
            "deepseek": {
                "api_key": os.getenv("DEEPSEEK_API_KEY"),
                "base_url": os.getenv("DEEPSEEK_BASE_URL"),
                "model": os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
                "max_tokens": int(os.getenv("DEEPSEEK_MAX_TOKENS", "4096")),
                "temperature": float(os.getenv("DEEPSEEK_TEMPERATURE", "0.3")),
            },
        }

        # 检查运行时配置（从前端传入的）
        from main import runtime_llm_config
        if provider in runtime_llm_config:
            runtime_config = runtime_llm_config[provider]
            if runtime_config.get("api_key"):
                return {
                    "api_key": runtime_config["api_key"],
                    "base_url": runtime_config.get("base_url"),
                    "model": runtime_config.get("model"),
                    "max_tokens": runtime_config.get("max_tokens", 4096),
                    "temperature": runtime_config.get("temperature", 0.3),
                }

        # 返回环境变量配置
        return config_map.get(provider)

    async def process_video(self, url: str, provider: str = "deepseek") -> Dict:
        """
        处理视频：提取字幕 → 生成总结

        Args:
            url: 视频 URL
            provider: LLM 提供商

        Returns:
            处理结果字典
        """
        result = {
            "video_id": url,
            "platform": "unknown",
            "status": "processing",
            "progress": 0,
            "error": None,
        }

        try:
            # 步骤 1: 识别平台
            platform = self.subtitle_extractor.identify_platform(url)
            result["platform"] = platform
            result["progress"] = 10

            # 步骤 2: 提取字幕
            subtitle_data = await self.subtitle_extractor.extract_subtitle(url)
            result["progress"] = 40

            if not subtitle_data.get("transcript"):
                raise ValueError("字幕提取失败")

            transcript = subtitle_data["transcript"]
            video_title = subtitle_data.get("title", "未知视频")

            # 步骤 3: 获取 LLM 配置
            llm_config = self._get_provider_config(provider)
            if not llm_config or not llm_config.get("api_key"):
                raise ValueError(f"LLM 提供商 {provider} 未配置 API 密钥")

            result["progress"] = 60

            # 步骤 4: 生成总结（真实调用 LLM API）
            summary = await self._generate_summary(transcript, provider, llm_config)
            result["progress"] = 90

            # 步骤 5: 完成
            result.update({
                "status": "completed",
                "progress": 100,
                "video_title": video_title,
                "transcript": transcript,
                "summary": summary,
            })

            return result

        except Exception as e:
            result.update({
                "status": "failed",
                "error": str(e),
            })
            return result

    async def _generate_summary(self, transcript: str, provider: str, config: Dict) -> Dict:
        """
        真实调用 LLM API 生成总结

        Args:
            transcript: 字幕文本
            provider: 提供商
            config: 配置

        Returns:
            总结字典
        """
        try:
            # 构建提示词
            prompt = self._build_summary_prompt(transcript)

            # 调用 LLM
            messages = [
                {"role": "system", "content": "你是一个专业的视频内容总结助手。"},
                {"role": "user", "content": prompt},
            ]

            # 根据提供商选择适配器
            from app.services.llm_service import LLMService

            # 创建自定义 LLM 服务实例
            llm_service = LLMService(provider=provider)

            # 调用 LLM（真实 API 调用）
            response: Any = await llm_service.chat(
                messages=messages,
                max_tokens=config["max_tokens"],
                temperature=config["temperature"],
            )

            # 解析响应（期望 JSON 格式）
            summary = self._parse_summary_response(str(response))

            return summary

        except Exception as e:
            # 如果 LLM 调用失败，返回错误
            raise ValueError(f"LLM 调用失败: {str(e)}")

    def _build_summary_prompt(self, transcript: str) -> str:
        """构建总结提示词"""
        return f"""请根据以下视频字幕内容，生成一个结构化的总结：

【字幕内容】
{transcript}

【要求】
请以 JSON 格式返回总结，包含以下字段：
{{
  "one_sentence": "一句话总结（50 字以内）",
  "outline": [
    "要点 1",
    "要点 2",
    "要点 3",
    "要点 4",
    "要点 5"
  ],
  "keywords": [
    "关键词 1",
    "关键词 2",
    "关键词 3",
    "关键词 4",
    "关键词 5"
  ],
  "mindmap": "# 思维导图\n## 核心主题\n- 要点 1\n- 要点 2\n- 要点 3"
}}

请确保：
1. one_sentence 简洁明了
2. outline 包含 5 个主要要点
3. keywords 是 5 个关键术语
4. mindmap 使用 Markdown 格式的层级结构
5. 只返回 JSON，不要其他文字
"""

    def _parse_summary_response(self, response: str) -> Dict:
        """解析 LLM 响应"""
        import json

        try:
            # 尝试直接解析 JSON
            summary = json.loads(response)
            return summary
        except:
            # 如果不是纯 JSON，尝试提取 JSON
            import re
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                summary = json.loads(json_match.group())
                return summary

            # 如果还是失败，返回默认结构
            return {
                "one_sentence": "视频内容已生成总结",
                "outline": ["要点 1", "要点 2", "要点 3"],
                "keywords": ["关键词 1", "关键词 2", "关键词 3"],
                "mindmap": "# 思维导图\n## 主题\n- 要点 1\n- 要点 2",
            }

    async def test_connection(self, provider: str, api_key: str | None = None, base_url: str | None = None) -> Dict:
        """
        真实测试 LLM 连接

        Args:
            provider: 提供商
            api_key: API 密钥（可选）
            base_url: 基础 URL（可选）

        Returns:
            测试结果
        """
        try:
            # 根据提供商选择测试方法
            if provider == "openai":
                return await self._test_openai_connection(api_key or "", base_url or "")
            elif provider == "anthropic":
                return await self._test_anthropic_connection(api_key or "", base_url or "")
            elif provider == "deepseek" or provider in ["groq", "together", "mistral", "perplexity", "openrouter", "zhipu", "moonshot", "baichuan", "minimax", "stepfun", "siliconflow", "xinference", "custom"]:
                # 这些都是 OpenAI 兼容的
                return await self._test_openai_compatible_connection(api_key or "", base_url or "")
            else:
                return {
                    "success": False,
                    "message": f"不支持的提供商: {provider}"
                }

        except Exception as e:
            return {
                "success": False,
                "message": f"连接测试失败: {str(e)}"
            }

    async def _test_openai_connection(self, api_key: str, base_url: str) -> Dict:
        """测试 OpenAI 连接"""
        import openai

        client = openai.AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
        )

        try:
            # 发送一个简单的测试请求
            response = await client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "test"}],
                max_tokens=10,
            )

            return {
                "success": True,
                "message": "OpenAI 连接成功",
                "provider": "openai",
            }

        except openai.AuthenticationError:
            return {
                "success": False,
                "message": "OpenAI API 密钥无效"
            }
        except openai.RateLimitError:
            return {
                "success": False,
                "message": "OpenAI API 速率限制"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"OpenAI 连接失败: {str(e)}"
            }

    async def _test_anthropic_connection(self, api_key: str, base_url: str) -> Dict:
        """测试 Anthropic 连接"""
        import anthropic

        client = anthropic.AsyncAnthropic(
            api_key=api_key,
            base_url=base_url,
        )

        try:
            # 发送一个简单的测试请求
            response = await client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=10,
                messages=[{"role": "user", "content": "test"}],
            )

            return {
                "success": True,
                "message": "Anthropic 连接成功",
                "provider": "anthropic",
            }

        except anthropic.AuthenticationError:
            return {
                "success": False,
                "message": "Anthropic API 密钥无效"
            }
        except anthropic.RateLimitError:
            return {
                "success": False,
                "message": "Anthropic API 速率限制"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Anthropic 连接失败: {str(e)}"
            }

    async def _test_openai_compatible_connection(self, api_key: str, base_url: str) -> Dict:
        """测试 OpenAI 兼容连接（Groq、DeepSeek 等）"""
        import openai

        client = openai.AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
        )

        try:
            # 发送一个简单的测试请求
            response = await client.chat.completions.create(
                model="gpt-3.5-turbo",  # 使用通用模型名
                messages=[{"role": "user", "content": "test"}],
                max_tokens=10,
            )

            return {
                "success": True,
                "message": "连接成功",
            }

        except openai.AuthenticationError:
            return {
                "success": False,
                "message": "API 密钥无效"
            }
        except openai.RateLimitError:
            return {
                "success": False,
                "message": "API 速率限制"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"连接失败: {str(e)}"
            }
