"""
字幕提取服务
支持 YouTube, Bilibili, TikTok, Twitter 等平台
"""
import re
from typing import Optional, Dict
from pathlib import Path

from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled
from bilibili_api import video, Credential
import pysubs2


class SubtitleExtractor:
    """字幕提取器"""

    def __init__(self):
        self.credential = None  # Bilibili 认证（可选）

    def identify_platform(self, url: str) -> Optional[str]:
        """
        识别视频平台

        Args:
            url: 视频 URL

        Returns:
            平台标识符（youtube/bilibili/tiktok/twitter）
        """
        patterns = {
            "youtube": r"(youtube\.com|youtu\.be)",
            "bilibili": r"bilibili\.com",
            "tiktok": r"tiktok\.com",
            "twitter": r"(twitter\.com|x\.com)",
        }

        for platform, pattern in patterns.items():
            if re.search(pattern, url, re.IGNORECASE):
                return platform

        return None

    async def extract_subtitle(self, url: str) -> Dict:
        """
        提取字幕

        Args:
            url: 视频 URL

        Returns:
            字典包含：
            - video_id: 视频 ID
            - platform: 平台
            - title: 视频标题（可选）
            - transcript: 字幕文本
            - subtitles: 字幕列表（带时间戳）
        """
        platform = self.identify_platform(url)

        if not platform:
            raise ValueError("不支持的视频平台")

        if platform == "youtube":
            return await self._extract_youtube(url)
        elif platform == "bilibili":
            return await self._extract_bilibili(url)
        elif platform == "tiktok":
            return await self._extract_tiktok(url)
        elif platform == "twitter":
            return await self._extract_twitter(url)
        else:
            raise ValueError(f"不支持的平台: {platform}")

    async def _extract_youtube(self, url: str) -> Dict:
        """提取 YouTube 字幕"""
        # 提取视频 ID
        video_id = self._extract_youtube_id(url)

        try:
            # 获取字幕列表
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

            # 尝试获取中文或英文字幕
            transcript = None
            for lang in ["zh-Hans", "zh-CN", "zh", "en"]:
                try:
                    transcript = transcript_list.find_transcript([lang])
                    break
                except:
                    continue

            if not transcript:
                # 获取自动生成的字幕
                transcript = transcript_list.find_generated_transcript(['zh', 'en'])

            # 获取字幕数据
            data = transcript.fetch()

            # 组合文本和带时间戳的字幕
            transcript_text = " ".join([item["text"] for item in data])

            return {
                "video_id": video_id,
                "platform": "youtube",
                "title": None,  # 需要额外调用 YouTube API
                "transcript": transcript_text,
                "subtitles": data
            }

        except TranscriptsDisabled:
            raise ValueError("该视频未启用字幕")
        except Exception as e:
            raise ValueError(f"提取字幕失败: {str(e)}")

    async def _extract_bilibili(self, url: str) -> Dict:
        """提取 Bilibili 字幕"""
        # 提取 BV 号
        bvid = self._extract_bilibili_bvid(url)

        try:
            # 创建视频对象
            v = video.Video(bvid=bvid, credential=self.credential)

            # 获取视频信息
            info = await v.get_info()

            # 获取字幕列表
            sub_list = await v.get_subtitle(info["cid"])

            if not sub_list or not sub_list.get("subtitles"):
                raise ValueError("该视频未上传字幕")

            # 获取第一个字幕
            sub_url = sub_list["subtitles"][0]["subtitle_url"]
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.get(sub_url)
                subtitle_data = response.json()

            # 解析字幕数据
            body = subtitle_data["body"]
            transcript_text = " ".join([item["content"] for item in body])

            return {
                "video_id": bvid,
                "platform": "bilibili",
                "title": info["title"],
                "transcript": transcript_text,
                "subtitles": body
            }

        except Exception as e:
            raise ValueError(f"提取字幕失败: {str(e)}")

    async def _extract_tiktok(self, url: str) -> Dict:
        """提取 TikTok 字幕"""
        # TikTok 字幕通常在视频描述中，需要用 Whisper
        raise ValueError("TikTok 需要使用 Whisper 进行语音转录")

    async def _extract_twitter(self, url: str) -> Dict:
        """提取 Twitter 字幕"""
        # Twitter 需要使用 Whisper 进行语音转录
        raise ValueError("Twitter 需要使用 Whisper 进行语音转录")

    def _extract_youtube_id(self, url: str) -> str:
        """从 URL 提取 YouTube 视频 ID"""
        patterns = [
            r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",
            r"(?:embed\/)([0-9A-Za-z_-]{11})",
            r"(?:v\/)([0-9A-Za-z_-]{11})",
        ]
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        raise ValueError("无法解析 YouTube 视频 ID")

    def _extract_bilibili_bvid(self, url: str) -> str:
        """从 URL 提取 Bilibili BV 号"""
        match = re.search(r"(BV[a-zA-Z0-9]+)", url)
        if match:
            return match.group(1)
        raise ValueError("无法解析 Bilibili BV 号")
