"""
Yuan-RAG 向量化服务
使用通义千问 (DashScope) Embedding 模型进行文本向量化
使用 LangChain 进行文本分割
使用 ChromaDB 进行向量存储
"""

import logging
from typing import Optional

import chromadb
import dashscope
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import settings, CHROMA_DIR

logger = logging.getLogger(__name__)

# ChromaDB 集合名称
COLLECTION_NAME = "yuan_rag_knowledge"


class DashScopeEmbedding:
    """通义千问 Embedding 封装"""

    def __init__(self, model: str = None, api_key: str = None):
        self.model = model or settings.embedding_model
        self.api_key = api_key or settings.dashscope_api_key
        if self.api_key:
            dashscope.api_key = self.api_key

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """批量文本向量化"""
        if not texts:
            return []

        all_embeddings = []
        # DashScope 每次最多处理 25 条文本
        batch_size = 25
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            resp = dashscope.TextEmbedding.call(
                model=self.model,
                input=batch,
                text_type="document",
            )
            if resp.status_code != 200:
                raise RuntimeError(
                    f"DashScope Embedding 调用失败: {resp.code} - {resp.message}"
                )
            batch_embeddings = [item["embedding"] for item in resp.output["embeddings"]]
            all_embeddings.extend(batch_embeddings)

        return all_embeddings

    def embed_query(self, text: str) -> list[float]:
        """单条查询文本向量化"""
        resp = dashscope.TextEmbedding.call(
            model=self.model,
            input=[text],
            text_type="query",
        )
        if resp.status_code != 200:
            raise RuntimeError(
                f"DashScope Embedding 调用失败: {resp.code} - {resp.message}"
            )
        return resp.output["embeddings"][0]["embedding"]


class VectorizerService:
    """向量化服务：文本分割 + Embedding + ChromaDB 存储"""

    def __init__(self):
        self.embedding = DashScopeEmbedding()
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", "。", "！", "？", ".", "!", "?", "；", ";", " ", ""],
        )
        # 初始化 ChromaDB 持久化客户端
        self.chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        self._collection: Optional[chromadb.Collection] = None

    @property
    def collection(self) -> chromadb.Collection:
        """获取或创建 ChromaDB 集合"""
        if self._collection is None:
            self._collection = self.chroma_client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def vectorize_documents(self, documents: list[dict], file_id: str) -> int:
        """
        将解析后的文档进行分割、向量化并存入 ChromaDB

        Args:
            documents: 文档列表 [{"text": str, "page": int|None, "source": str}]
            file_id: 文件唯一标识

        Returns:
            int: 存入的文本块数量
        """
        all_chunks = []
        all_metadatas = []
        all_ids = []

        for doc in documents:
            # 使用 LangChain 文本分割器分割文本
            chunks = self.text_splitter.split_text(doc["text"])

            for j, chunk in enumerate(chunks):
                chunk_id = f"{file_id}_{len(all_chunks)}"
                all_chunks.append(chunk)
                all_metadatas.append({
                    "file_id": file_id,
                    "source": doc["source"],
                    "page": doc.get("page") or 0,
                    "chunk_index": j,
                })
                all_ids.append(chunk_id)

        if not all_chunks:
            logger.warning(f"文件 {file_id} 没有生成有效文本块")
            return 0

        # 批量生成 Embedding
        logger.info(f"开始向量化 {len(all_chunks)} 个文本块...")
        embeddings = self.embedding.embed_texts(all_chunks)

        # 存入 ChromaDB
        self.collection.add(
            ids=all_ids,
            embeddings=embeddings,
            documents=all_chunks,
            metadatas=all_metadatas,
        )

        logger.info(f"文件 {file_id} 向量化完成，共 {len(all_chunks)} 个文本块")
        return len(all_chunks)

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """
        语义搜索

        Args:
            query: 查询文本
            top_k: 返回结果数量

        Returns:
            list[dict]: 搜索结果列表
        """
        # 如果集合为空，直接返回
        if self.collection.count() == 0:
            return []

        # 查询文本向量化
        query_embedding = self.embedding.embed_query(query)

        # ChromaDB 查询
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        # 格式化结果
        search_results = []
        if results and results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                distance = results["distances"][0][i]
                # ChromaDB cosine distance → similarity score
                score = 1.0 - distance

                search_results.append({
                    "content": results["documents"][0][i],
                    "source": results["metadatas"][0][i].get("source", "unknown"),
                    "page": results["metadatas"][0][i].get("page", 0) or None,
                    "score": round(score, 4),
                    "chunk_id": results["ids"][0][i],
                    "file_id": results["metadatas"][0][i].get("file_id", ""),
                })

        return search_results

    def delete_by_file_id(self, file_id: str) -> int:
        """
        删除指定文件的所有向量数据

        Args:
            file_id: 文件ID

        Returns:
            int: 删除的文本块数量
        """
        try:
            # 查询该文件的所有 chunk
            results = self.collection.get(
                where={"file_id": file_id},
                include=[],
            )
            count = len(results["ids"]) if results["ids"] else 0

            if count > 0:
                self.collection.delete(
                    where={"file_id": file_id}
                )
                logger.info(f"已删除文件 {file_id} 的 {count} 个文本块")

            return count
        except Exception as e:
            logger.error(f"删除向量数据失败: {e}")
            return 0

    def get_stats(self) -> dict:
        """获取向量库统计信息"""
        try:
            count = self.collection.count()
            return {"total_chunks": count}
        except Exception:
            return {"total_chunks": 0}

    def reset(self) -> None:
        """重置向量库，删除所有数据"""
        try:
            self.chroma_client.delete_collection(COLLECTION_NAME)
            self._collection = None
            logger.info("向量库已重置")
        except Exception as e:
            logger.warning(f"重置向量库时出错: {e}")
            self._collection = None


# 全局服务实例
vectorizer_service = VectorizerService()
