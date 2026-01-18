"""
Whisper ASR API 路由
处理本地文件转录
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
import asyncio
from pathlib import Path

from app.services.whisper_service import get_transcriber
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/transcribe")
async def transcribe_file(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None)
):
    """
    转录上传的音频/视频文件

    Args:
        file: 音频/视频文件
        description: 文件描述

    Returns:
        转录结果
    """
    # 验证文件类型
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.ALLOWED_VIDEO_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {file_ext}"
        )

    # 保存文件
    upload_path = Path(settings.UPLOAD_DIR) / file.filename
    content = await file.read()

    with open(upload_path, "wb") as f:
        f.write(content)

    logger.info(f"文件已保存: {upload_path}")

    # 转录
    transcriber = get_transcriber()

    # 进度回调
    progress_updates = []
    def progress_callback(progress: float, message: str):
        progress_updates.append({"progress": progress, "message": message})
        logger.info(f"转录进度: {progress * 100:.1f}% - {message}")

    try:
        result = await transcriber.transcribe_file(
            str(upload_path),
            progress_callback=progress_callback
        )

        return {
            "status": "success",
            "filename": file.filename,
            "description": description,
            "transcript": result["text"],
            "segments": result["segments"],
            "language": result["language"],
            "duration": result["duration"],
            "model": result["model"],
            "progress": progress_updates
        }

    except Exception as e:
        logger.error(f"转录失败: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"转录失败: {str(e)}"
        )
    finally:
        # 清理临时文件（可选）
        # upload_path.unlink()
        pass


@router.post("/estimate-cost")
async def estimate_cost(
    file: UploadFile = File(...),
    duration: Optional[float] = Form(None)
):
    """
    估算转录成本和时间

    Args:
        file: 音频/视频文件
        duration: 音频时长（秒），如果提供则不检测

    Returns:
        估算结果
    """
    transcriber = get_transcriber()

    # 保存临时文件以检测时长
    if duration is None:
        upload_path = Path(settings.UPLOAD_DIR) / file.filename
        content = await file.read()

        with open(upload_path, "wb") as f:
            f.write(content)

        try:
            result = transcriber.estimate_cost(str(upload_path))
        finally:
            upload_path.unlink()
    else:
        result = transcriber.estimate_cost("", duration=duration)

    return {
        "model": result["model"],
        "duration_seconds": result["duration_seconds"],
        "duration_minutes": result["duration_minutes"],
        "estimated_time_seconds": result["estimated_time_seconds"],
        "estimated_time_minutes": result["estimated_time_minutes"],
        "estimated_tokens": result["estimated_tokens"]
    }


@router.get("/model-info")
async def get_model_info():
    """
    获取当前 Whisper 模型信息
    """
    transcriber = get_transcriber()
    info = transcriber.get_model_info()
    return info


@router.get("/models")
async def get_available_models():
    """
    获取可用的 Whisper 模型列表
    """
    models = [
        {
            "name": "tiny",
            "size": "39 MB",
            "speed": "~32x",
            "accuracy": "低",
            "description": "最快速度，适合快速测试"
        },
        {
            "name": "base",
            "size": "74 MB",
            "speed": "~16x",
            "accuracy": "中低",
            "description": "速度较快，适合日常使用"
        },
        {
            "name": "small",
            "size": "244 MB",
            "speed": "~6x",
            "accuracy": "中",
            "description": "平衡速度和准确率"
        },
        {
            "name": "medium",
            "size": "769 MB",
            "speed": "~2x",
            "accuracy": "中高",
            "description": "准确率较高"
        },
        {
            "name": "large",
            "size": "1550 MB",
            "speed": "1x",
            "accuracy": "高",
            "description": "最高准确率（V1）"
        },
        {
            "name": "large-v2",
            "size": "1550 MB",
            "speed": "1x",
            "accuracy": "高",
            "description": "最高准确率（V2）"
        },
        {
            "name": "large-v3",
            "size": "1550 MB",
            "speed": "1x",
            "accuracy": "最高",
            "description": "最新版本，最佳准确率（推荐）"
        }
    ]

    return {
        "models": models,
        "current": settings.WHISPER_MODEL
    }


@router.get("/stream")
async def transcribe_stream(
    file_path: str
):
    """
    流式转录（实时输出转录片段）

    Args:
        file_path: 文件路径（已在服务器上的文件）

    Returns:
        流式响应
    """
    from fastapi.responses import StreamingResponse
    import json

    transcriber = get_transcriber()

    async def generate():
        async for segment in transcriber.transcribe_stream(file_path):
            data = json.dumps(segment, ensure_ascii=False)
            yield f"data: {data}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )
