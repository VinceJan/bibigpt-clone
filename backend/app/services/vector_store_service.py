"""
Chroma 向量数据库服务
实现文本分段、嵌入、检索
"""
from typing import List, Dict, Optional
from pathlib import Path
import logging
from app.core.config import settings
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)


class VectorStoreService:
    """Chroma 向量数据库服务"""

    def __init__(self, provider: str = "openai"):
        self.provider = provider
        self.collection_name = settings.CHROMA_COLLECTION_NAME
        self.llm_service = LLMService(provider=provider)
        self.collection = None

    async def _get_collection(self):
        """获取或创建 Chroma 集合"""
        if self.collection is None:
            import chromadb

            # 持久化到本地
            client = chromadb.PersistentClient(
                path=settings.CHROMA_PERSIST_DIR
            )

            # 获取或创建集合
            try:
                self.collection = client.get_collection(
                    name=self.collection_name
                )
                logger.info(f"✅ 加载现有集合: {self.collection_name}")
            except:
                self.collection = client.create_collection(
                    name=self.collection_name
                )
                logger.info(f"✅ 创建新集合: {self.collection_name}")

        return self.collection

    async def index_video(
        self,
        video_id: str,
        transcript: str,
        metadata: Optional[Dict] = None
    ) -> List[str]:
        """
        将视频字幕索引到向量数据库

        Args:
            video_id: 视频 ID
            transcript: 字幕文本
            metadata: 额外的元数据（标题、作者等）

        Returns:
            文本分段 ID 列表
        """
        # 文本分段
        chunks = self._split_text(transcript)

        if not chunks:
            logger.warning(f"⚠️ 视频内容为空，跳过索引: {video_id}")
            return []

        # 为每个分段生成嵌入向量
        embeddings = []
        for chunk in chunks:
            embedding = await self.llm_service.get_embedding(chunk)
            embeddings.append(embedding)

        # 准备文档和 IDs
        documents = chunks
        ids = [f"{video_id}_chunk_{i}" for i in range(len(chunks))]

        # 准备元数据
        metadatas = [
            {
                "video_id": video_id,
                "chunk_index": i,
                "chunk_length": len(chunk),
                **(metadata or {})
            }
            for i in range(len(chunks))
        ]

        # 添加到集合
        collection = await self._get_collection()

        collection.add(
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )

        logger.info(f"✅ 已索引 {len(chunks)} 个文本片段: {video_id}")
        return ids

    def _split_text(
        self,
        text: str,
        chunk_size: int = 500,
        chunk_overlap: int = 50
    ) -> List[str]:
        """
        将文本分段

        Args:
            text: 输入文本
            chunk_size: 每段的最大字符数
            chunk_overlap: 段之间的重叠字符数

        Returns:
            文本分段列表
        """
        if not text:
            return []

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            start = end - chunk_overlap

        # 去除过短的分段（小于 50 字符）
        chunks = [c for c in chunks if len(c) >= 50]

        return chunks

    async def search_similar(
        self,
        query: str,
        video_id: Optional[str] = None,
        top_k: int = 5
    ) -> List[Dict]:
        """
        语义检索相关的文本片段

        Args:
            query: 查询文本
            video_id: 限制搜索范围到特定视频（可选）
            top_k: 返回的结果数量

        Returns:
            相关文本片段列表
        """
        collection = await self._get_collection()

        # 生成查询嵌入向量
        query_embedding = await self.llm_service.get_embedding(query)

        # 构建查询过滤器
        where = {}
        if video_id:
            where["video_id"] = video_id

        # 执行查询
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where if where else None
        )

        # 格式化结果
        formatted_results = []
        if results and results.get("documents"):
            for i in range(len(results["documents"][0])):
                formatted_results.append({
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else None,
                    "id": results["ids"][0][i] if "ids" in results else None
                })

        logger.info(f"🔍 检索到 {len(formatted_results)} 个相关片段: {query}")
        return formatted_results

    async def delete_video(self, video_id: str) -> bool:
        """
        删除视频的所有索引

        Args:
            video_id: 视频 ID

        Returns:
            是否成功
        """
        collection = await self._get_collection()

        try:
            # 获取该视频的所有文档 ID
            results = collection.get(
                where={"video_id": video_id}
            )

            if results and results.get("ids"):
                # 删除文档
                collection.delete(ids=results["ids"])
                logger.info(f"✅ 已删除索引: {video_id}")
                return True
            return False

        except Exception as e:
            logger.error(f"❌ 删除索引失败: {str(e)}")
            return False

    async def get_video_chunks(
        self,
        video_id: str
    ) -> List[Dict]:
        """
        获取视频的所有文本片段

        Args:
            video_id: 视频 ID

        Returns:
            文本片段列表（按顺序）
        """
        collection = await self._get_collection()

        results = collection.get(
            where={"video_id": video_id}
        )

        formatted_chunks = []
        if results and results.get("documents"):
            # 按 chunk_index 排序
            chunks_data = list(zip(
                results.get("ids", []),
                results.get("documents", []),
                results.get("metadatas", [])
            ))

            # 排序
            chunks_data.sort(key=lambda x: x[2].get("chunk_index", 0))

            for chunk_id, text, metadata in chunks_data:
                formatted_chunks.append({
                    "id": chunk_id,
                    "text": text,
                    "metadata": metadata
                })

        return formatted_chunks

    async def get_collection_stats(self) -> Dict:
        """
        获取集合统计信息

        Returns:
            统计信息字典
        """
        collection = await self._get_collection()

        count = collection.count()

        return {
            "collection_name": self.collection_name,
            "document_count": count,
            "persist_directory": settings.CHROMA_PERSIST_DIR
        }

    async def search_multi_query(
        self,
        queries: List[str],
        video_id: Optional[str] = None,
        top_k: int = 3
    ) -> Dict[str, List[Dict]]:
        """
        多查询检索

        Args:
            queries: 查询文本列表
            video_id: 限制搜索范围
            top_k: 每个查询返回的结果数量

        Returns:
            字典 {查询文本: 结果列表}
        """
        results_dict = {}

        for query in queries:
            results = await self.search_similar(
                query=query,
                video_id=video_id,
                top_k=top_k
            )
            results_dict[query] = results

        return results_dict


# 单例模式
_vector_store_instances: Dict[str, VectorStoreService] = {}


def get_vector_store(provider: str = "openai") -> VectorStoreService:
    """获取向量数据库服务单例"""
    if provider not in _vector_store_instances:
        _vector_store_instances[provider] = VectorStoreService(provider=provider)
    return _vector_store_instances[provider]
