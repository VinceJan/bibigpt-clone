"""
Whisper ASR 转录服务
处理本地音频/视频文件的语音转文字
"""
from pathlib import Path
from typing import Optional, AsyncGenerator
import asyncio
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class WhisperTranscriber:
    """Whisper 转录器类"""

    def __init__(self):
        self.model = None
        self.model_name = settings.WHISPER_MODEL
        self.device = settings.WHISPER_DEVICE
        self.language = settings.WHISPER_LANGUAGE

    def _load_model(self):
        """加载 Whisper 模型（延迟加载）"""
        if self.model is None:
            logger.info(f"🎧 加载 Whisper 模型: {self.model_name}")
            import whisper
            self.model = whisper.load_model(
                self.model_name,
                device=self.device
            )
            logger.info(f"✅ Whisper 模型加载完成")

    async def transcribe_file(
        self,
        file_path: str,
        progress_callback: Optional[callable] = None
    ) -> dict:
        """
        转录音频/视频文件

        Args:
            file_path: 文件路径
            progress_callback: 进度回调函数 callback(progress: float, message: str)

        Returns:
            字典包含：
            - text: 转录文本
            - segments: 分段（带时间戳）
            - language: 检测到的语言
            - duration: 音频时长（秒）
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")

        # 检查文件类型
        if file_path.suffix.lower() not in settings.ALLOWED_VIDEO_EXTENSIONS:
            raise ValueError(f"不支持的文件类型: {file_path.suffix}")

        # 加载模型
        if progress_callback:
            progress_callback(0.1, "加载 Whisper 模型...")

        self._load_model()

        if progress_callback:
            progress_callback(0.3, f"正在转录: {file_path.name}...")

        # 执行转录（在线程池中运行，因为 Whisper 是 CPU/GPU 密集型）
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            self._transcribe_sync,
            str(file_path),
            progress_callback
        )

        if progress_callback:
            progress_callback(1.0, "转录完成")

        logger.info(f"✅ 转录完成: {file_path.name}")
        return result

    def _transcribe_sync(
        self,
        file_path: str,
        progress_callback: Optional[callable] = None
    ) -> dict:
        """
        同步执行转录

        Args:
            file_path: 文件路径
            progress_callback: 进度回调函数

        Returns:
            转录结果字典
        """
        # Whisper 转录选项
        options = {
            "language": self.language if self.language != "auto" else None,
            "task": "transcribe",
            "word_timestamps": True,  # 包含词级别时间戳
            "fp16": False,  # 禁用 FP16 以提高兼容性
        }

        # 执行转录
        result = self.model.transcribe(file_path, **options)

        # 提取信息
        segments = result.get("segments", [])

        # 组合完整文本
        full_text = " ".join([seg["text"].strip() for seg in segments])

        # 格式化分段
        formatted_segments = []
        for seg in segments:
            formatted_segments.append({
                "start": seg["start"],
                "end": seg["end"],
                "text": seg["text"].strip(),
                "words": seg.get("words", [])
            })

        return {
            "text": full_text,
            "segments": formatted_segments,
            "language": result.get("language", self.language),
            "duration": result.get("duration", 0),
            "model": self.model_name
        }

    async def transcribe_stream(
        self,
        file_path: str
    ) -> AsyncGenerator[dict, None]:
        """
        流式转录（实时输出转录片段）

        Args:
            file_path: 文件路径

        Yields:
            转录片段字典（带时间戳）
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")

        # 加载模型
        self._load_model()

        # 执行转录
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            self._transcribe_sync,
            str(file_path),
            None
        )

        # 流式输出分段
        for segment in result["segments"]:
            yield {
                "start": segment["start"],
                "end": segment["end"],
                "text": segment["text"]
            }
            # 模拟延迟，避免过快输出
            await asyncio.sleep(0.05)

    def estimate_duration(self, file_path: str) -> float:
        """
        估算音频时长

        Args:
            file_path: 文件路径

        Returns:
            音频时长（秒）
        """
        try:
            import librosa
            duration = librosa.get_duration(filename=file_path)
            return duration
        except Exception as e:
            logger.warning(f"无法估算时长: {str(e)}")
            return 0.0

    def estimate_cost(
        self,
        file_path: str,
        duration: Optional[float] = None
    ) -> dict:
        """
        估算转录成本

        Args:
            file_path: 文件路径
            duration: 音频时长（秒），如果为 None 则自动检测

        Returns:
            成本估算字典
        """
        if duration is None:
            duration = self.estimate_duration(file_path)

        # Whisper 模型推理速度估算（秒/秒音频）
        model_speed = {
            "tiny": 0.05,
            "base": 0.1,
            "small": 0.2,
            "medium": 0.5,
            "large": 1.0,
            "large-v2": 1.2,
            "large-v3": 1.5
        }

        speed_factor = model_speed.get(self.model_name, 1.0)
        estimated_time = duration * speed_factor

        # 估算 token 数（1 分钟 ≈ 150 tokens）
        estimated_tokens = int((duration / 60) * 150)

        return {
            "duration_seconds": duration,
            "duration_minutes": duration / 60,
            "estimated_time_seconds": estimated_time,
            "estimated_time_minutes": estimated_time / 60,
            "estimated_tokens": estimated_tokens,
            "model": self.model_name
        }

    def get_model_info(self) -> dict:
        """获取模型信息"""
        model_sizes = {
            "tiny": "39 MB, ~32x 相对速度",
            "base": "74 MB, ~16x 相对速度",
            "small": "244 MB, ~6x 相对速度",
            "medium": "769 MB, ~2x 相对速度",
            "large": "1550 MB, 基准速度",
            "large-v2": "1550 MB, 基准速度",
            "large-v3": "1550 MB, 基准速度 (最新)"
        }

        return {
            "model": self.model_name,
            "device": self.device,
            "language": self.language,
            "size_info": model_sizes.get(self.model_name, "未知")
        }


# 单例模式
_transcriber_instance: Optional[WhisperTranscriber] = None


def get_transcriber() -> WhisperTranscriber:
    """获取转录器单例"""
    global _transcriber_instance
    if _transcriber_instance is None:
        _transcriber_instance = WhisperTranscriber()
    return _transcriber_instance
