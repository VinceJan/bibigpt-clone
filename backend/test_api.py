"""
后端测试脚本
验证所有 API 端点的功能
"""
import asyncio
import httpx
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_BASE_URL = "http://localhost:8000/api"


class APITester:
    """API 测试器"""

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=60.0)
        self.test_results = []

    async def test_health(self):
        """测试健康检查端点"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/health")
            result = {
                "name": "健康检查",
                "status": "✅ 通过" if response.status_code == 200 else "❌ 失败",
                "response": response.json(),
            }
            self.test_results.append(result)
            logger.info(result["status"])
            return result["status"] == "✅ 通过"
        except Exception as e:
            self.test_results.append({
                "name": "健康检查",
                "status": "❌ 失败",
                "error": str(e)
            })
            logger.error(f"健康检查失败: {str(e)}")
            return False

    async def test_platforms(self):
        """测试获取支持的平台列表"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/video/platforms")
            result = {
                "name": "支持的平台",
                "status": "✅ 通过" if response.status_code == 200 else "❌ 失败",
                "response": response.json(),
            }
            self.test_results.append(result)
            logger.info(result["status"])
            return result["status"] == "✅ 通过"
        except Exception as e:
            self.test_results.append({
                "name": "支持的平台",
                "status": "❌ 失败",
                "error": str(e)
            })
            logger.error(f"平台列表获取失败: {str(e)}")
            return False

    async def test_video_urls(self):
        """测试视频 URL 处理"""
        try:
            payload = {
                "urls": [
                    "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    "https://www.bilibili.com/video/BV1xx411c7mu"
                ]
            }
            response = await self.client.post(
                f"{API_BASE_URL}/video/process-urls",
                json=payload
            )
            result = {
                "name": "视频 URL 处理",
                "status": "✅ 通过" if response.status_code == 200 else "❌ 失败",
                "response": response.json(),
            }
            self.test_results.append(result)
            logger.info(result["status"])
            return result["status"] == "✅ 通过"
        except Exception as e:
            self.test_results.append({
                "name": "视频 URL 处理",
                "status": "❌ 失败",
                "error": str(e)
            })
            logger.error(f"视频 URL 处理失败: {str(e)}")
            return False

    async def test_summary_generation(self):
        """测试总结生成"""
        try:
            payload = {
                "video_id": "test_video_001",
                "transcript": "这是一个测试视频的内容。AI 技术正在快速发展。",
                "provider": "openai",
                "summary_types": ["one_sentence", "outline", "keywords"]
            }
            response = await self.client.post(
                f"{API_BASE_URL}/summary/generate",
                json=payload
            )
            result = {
                "name": "总结生成",
                "status": "✅ 通过" if response.status_code == 200 else "❌ 失败",
                "response": response.json(),
            }
            self.test_results.append(result)
            logger.info(result["status"])
            return result["status"] == "✅ 通过"
        except Exception as e:
            self.test_results.append({
                "name": "总结生成",
                "status": "❌ 失败",
                "error": str(e)
            })
            logger.error(f"总结生成失败: {str(e)}")
            return False

    async def test_chat(self):
        """测试 AI 对话"""
        try:
            payload = {
                "video_id": "test_video_001",
                "message": "这个视频讲了什么？",
                "history": []
            }
            response = await self.client.post(
                f"{API_BASE_URL}/chat/ask",
                json=payload
            )
            result = {
                "name": "AI 对话",
                "status": "✅ 通过" if response.status_code == 200 else "❌ 失败",
                "response": response.json(),
            }
            self.test_results.append(result)
            logger.info(result["status"])
            return result["status"] == "✅ 通过"
        except Exception as e:
            self.test_results.append({
                "name": "AI 对话",
                "status": "❌ 失败",
                "error": str(e)
            })
            logger.error(f"AI 对话失败: {str(e)}")
            return False

    async def test_llm_settings(self):
        """测试 LLM 设置"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/settings/llm")
            result = {
                "name": "LLM 设置",
                "status": "✅ 通过" if response.status_code == 200 else "❌ 失败",
                "response": response.json(),
            }
            self.test_results.append(result)
            logger.info(result["status"])
            return result["status"] == "✅ 通过"
        except Exception as e:
            self.test_results.append({
                "name": "LLM 设置",
                "status": "❌ 失败",
                "error": str(e)
            })
            logger.error(f"LLM 设置获取失败: {str(e)}")
            return False

    async def test_cost_stats(self):
        """测试成本统计"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/settings/cost")
            result = {
                "name": "成本统计",
                "status": "✅ 通过" if response.status_code == 200 else "❌ 失败",
                "response": response.json(),
            }
            self.test_results.append(result)
            logger.info(result["status"])
            return result["status"] == "✅ 通过"
        except Exception as e:
            self.test_results.append({
                "name": "成本统计",
                "status": "❌ 失败",
                "error": str(e)
            })
            logger.error(f"成本统计获取失败: {str(e)}")
            return False

    async def test_export_templates(self):
        """测试导出模板"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/export/templates")
            result = {
                "name": "导出模板",
                "status": "✅ 通过" if response.status_code == 200 else "❌ 失败",
                "response": response.json(),
            }
            self.test_results.append(result)
            logger.info(result["status"])
            return result["status"] == "✅ 通过"
        except Exception as e:
            self.test_results.append({
                "name": "导出模板",
                "status": "❌ 失败",
                "error": str(e)
            })
            logger.error(f"导出模板获取失败: {str(e)}")
            return False

    async def test_whisper_models(self):
        """测试 Whisper 模型列表"""
        try:
            response = await self.client.get(f"{API_BASE_URL}/whisper/models")
            result = {
                "name": "Whisper 模型列表",
                "status": "✅ 通过" if response.status_code == 200 else "❌ 失败",
                "response": response.json(),
            }
            self.test_results.append(result)
            logger.info(result["status"])
            return result["status"] == "✅ 通过"
        except Exception as e:
            self.test_results.append({
                "name": "Whisper 模型列表",
                "status": "❌ 失败",
                "error": str(e)
            })
            logger.error(f"Whisper 模型列表获取失败: {str(e)}")
            return False

    async def run_all_tests(self):
        """运行所有测试"""
        logger.info("=" * 60)
        logger.info("开始后端 API 测试")
        logger.info("=" * 60)
        logger.info()

        tests = [
            self.test_health(),
            self.test_platforms(),
            self.test_video_urls(),
            self.test_summary_generation(),
            self.test_chat(),
            self.test_llm_settings(),
            self.test_cost_stats(),
            self.test_export_templates(),
            self.test_whisper_models(),
        ]

        results = await asyncio.gather(*tests, return_exceptions=True)

        logger.info()
        logger.info("=" * 60)
        logger.info("测试结果汇总")
        logger.info("=" * 60)
        logger.info()

        passed = sum(1 for r in results if r is True)
        failed = len(results) - passed

        logger.info(f"总测试数: {len(results)}")
        logger.info(f"通过: {passed}")
        logger.info(f"失败: {failed}")
        logger.info(f"成功率: {(passed / len(results) * 100):.1f}%")
        logger.info()

        # 详细结果
        for test in self.test_results:
            logger.info(f"{test['status']} {test['name']}")
            if 'error' in test:
                logger.info(f"  错误: {test['error']}")

        logger.info()
        logger.info("=" * 60)

        await self.client.close()

        return {
            "total": len(results),
            "passed": passed,
            "failed": failed,
            "success_rate": passed / len(results) if results else 0,
            "results": self.test_results
        }


async def main():
    """主函数"""
    tester = APITester()
    results = await tester.run_all_tests()

    # 保存测试结果
    import json
    output_file = Path(__file__).parent.parent.parent / "test_results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    logger.info(f"测试结果已保存到: {output_file}")

    # 返回退出码
    if results['failed'] > 0:
        exit(1)
    else:
        exit(0)


if __name__ == "__main__":
    asyncio.run(main())
