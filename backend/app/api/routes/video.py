"""
视频相关路由
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
from pydantic import BaseModel
import aiofiles
from pathlib import Path

router = APIRouter()


class VideoURLRequest(BaseModel):
    """视频 URL 请求模型"""
    urls: list[str]


class VideoResponse(BaseModel):
    """视频响应模型"""
    video_id: str
    platform: str
    title: Optional[str] = None
    status: str
    message: Optional[str] = None


@router.post("/process-urls", response_model=list[VideoResponse])
async def process_video_urls(request: VideoURLRequest):
    """
    处理视频 URL 列表
    支持 YouTube, Bilibili, TikTok, Twitter 等平台
    """
    from app.services.subtitle_extractor import SubtitleExtractor

    results = []
    extractor = SubtitleExtractor()

    for url in request.urls:
        try:
            # 识别平台
            platform = extractor.identify_platform(url)

            if not platform:
                results.append(VideoResponse(
                    video_id=url,
                    platform="unknown",
                    status="failed",
                    message="不支持的视频平台"
                ))
                continue

            # 提取字幕
            subtitle_data = await extractor.extract_subtitle(url)

            results.append(VideoResponse(
                video_id=subtitle_data.get("video_id", url),
                platform=platform,
                title=subtitle_data.get("title"),
                status="success",
                message="字幕提取成功"
            ))

        except Exception as e:
            results.append(VideoResponse(
                video_id=url,
                platform="unknown",
                status="failed",
                message=str(e)
            ))

    return results


@router.post("/upload")
async def upload_video_file(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None)
):
    """
    上传本地视频/音频文件
    支持 mp3, mp4, m4a, wav, flac 等格式
    """
    from app.core.config import settings

    # 验证文件类型
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="文件名为空"
        )
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.ALLOWED_VIDEO_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {file_ext}"
        )

    # 验证文件大小
    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"文件过大，最大支持 {settings.MAX_UPLOAD_SIZE // (1024*1024)}MB"
        )

    # 保存文件
    file_path = Path(settings.UPLOAD_DIR) / f"{Path(file.filename).stem}_{file_ext}"
    async with aiofiles.open(str(file_path), 'wb') as f:
        await f.write(content)

    return {
        "filename": file.filename,
        "path": str(file_path),
        "size": len(content),
        "description": description,
        "status": "uploaded"
    }


@router.get("/platforms")
async def get_supported_platforms():
    """
    获取支持的视频平台列表
    """
    return {
        "platforms": [
            {
                "name": "YouTube",
                "id": "youtube",
                "url_pattern": "youtube.com|youtu.be",
                "subtitle_support": "automatic"
            },
            {
                "name": "Bilibili",
                "id": "bilibili",
                "url_pattern": "bilibili.com",
                "subtitle_support": "manual + automatic"
            },
            {
                "name": "TikTok",
                "id": "tiktok",
                "url_pattern": "tiktok.com",
                "subtitle_support": "manual"
            },
            {
                "name": "Twitter (X)",
                "id": "twitter",
                "url_pattern": "twitter.com|x.com",
                "subtitle_support": "whisper only"
            }
        ]
    }
