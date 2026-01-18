"""
导出服务
支持 Markdown, PDF, PNG, JSON 等格式导出
"""
from typing import Dict


class ExportService:
    """导出服务类"""

    def export_markdown(self, summary: Dict) -> str:
        """导出为 Markdown 格式"""
        md_content = f"""# {summary.get('video_id', '视频总结')}

## 一句话总结
{summary.get('one_sentence', '无')}

## 关键词
{', '.join(summary.get('keywords', []))}

## 大纲笔记
"""

        # 格式化大纲
        outline = summary.get('outline', {})
        if isinstance(outline, dict) and 'sections' in outline:
            for section in outline['sections']:
                md_content += f"\n### {section.get('title', '')}\n"
                for point in section.get('points', []):
                    if isinstance(point, str):
                        md_content += f"- {point}\n"
                    elif isinstance(point, dict):
                        md_content += f"- {point.get('subpoints', '')}\n"

        return md_content

    def export_pdf(self, summary: Dict) -> bytes:
        """导出为 PDF 格式"""
        # 简化版本：返回 Markdown 内容的 bytes
        # 实际实现应该使用 weasyprint 或 pdfkit
        md_content = self.export_markdown(summary)
        return md_content.encode('utf-8')

    def export_mindmap_png(self, summary: Dict) -> bytes:
        """导出思维导图为 PNG 图片"""
        # 简化版本：返回占位符
        # 实际实现应该使用 mermaid 或 graphviz 渲染
        return b"Placeholder PNG image"

    def export_json(self, summary: Dict) -> str:
        """导出为 JSON 格式"""
        import json
        return json.dumps(summary, ensure_ascii=False, indent=2)
