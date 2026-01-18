"""
导出功能相关路由
"""
from fastapi import APIRouter, HTTPException
from typing import Literal, Optional
from pydantic import BaseModel
import io

router = APIRouter()


class ExportRequest(BaseModel):
    """导出请求模型"""
    video_id: str
    format: Literal["markdown", "pdf", "png", "json"]
    include_mindmap: bool = True
    include_outline: bool = True
    include_keywords: bool = True


@router.post("/export")
async def export_summary(request: ExportRequest):
    """
    导出视频总结为指定格式
    支持 Markdown, PDF, PNG (思维导图), JSON
    """
    from app.services.database_service import DatabaseService
    from app.services.export_service import ExportService
    from fastapi.responses import StreamingResponse

    # 获取总结数据
    db_service = DatabaseService()
    summary = await db_service.get_summary_by_video_id(request.video_id)

    if not summary:
        raise HTTPException(
            status_code=404,
            detail="未找到该视频的总结"
        )

    # 导出服务
    export_service = ExportService()

    # 根据格式导出
    if request.format == "markdown":
        content = export_service.export_markdown(summary)
        return StreamingResponse(
            io.BytesIO(content.encode("utf-8")),
            media_type="text/markdown",
            headers={"Content-Disposition": f'attachment; filename="{request.video_id}.md"'}
        )

    elif request.format == "pdf":
        content = export_service.export_pdf(summary)
        return StreamingResponse(
            io.BytesIO(content),
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{request.video_id}.pdf"'}
        )

    elif request.format == "png":
        content = export_service.export_mindmap_png(summary)
        return StreamingResponse(
            io.BytesIO(content),
            media_type="image/png",
            headers={"Content-Disposition": f'attachment; filename="{request.video_id}_mindmap.png"'}
        )

    elif request.format == "json":
        content = export_service.export_json(summary)
        return StreamingResponse(
            io.BytesIO(content.encode("utf-8")),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{request.video_id}.json"'}
        )

    else:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的导出格式: {request.format}"
        )


@router.get("/templates")
async def get_export_templates():
    """
    获取可用的导出模板
    """
    return {
        "templates": [
            {
                "id": "default",
                "name": "默认模板",
                "format": "markdown",
                "description": "包含所有总结要素的标准模板"
            },
            {
                "id": "minimal",
                "name": "精简模板",
                "format": "markdown",
                "description": "仅包含核心观点的精简版本"
            },
            {
                "id": "academic",
                "name": "学术模板",
                "format": "markdown",
                "description": "适合学术研究和论文引用的格式"
            },
            {
                "id": "presentation",
                "name": "演讲模板",
                "format": "pdf",
                "description": "适合演示和分享的 PDF 格式"
            }
        ]
    }
