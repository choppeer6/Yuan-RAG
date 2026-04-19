"""
Yuan-RAG 知识库管理服务
封装知识库的增删查操作
"""

import logging
import os
from pathlib import Path

from app.services.document_parser import document_parser
from app.services.vectorizer import vectorizer_service
from app.utils.file_utils import (
    get_all_files_metadata,
    get_directory_size,
    format_file_size,
    update_file_metadata,
    delete_file_metadata,
    get_file_metadata,
)
from config import UPLOAD_DIR, CHROMA_DIR

logger = logging.getLogger(__name__)


class KnowledgeBaseService:
    """知识库管理服务"""

    def process_file(self, file_path: str, file_id: str) -> int:
        """
        处理上传的文件：解析 → 向量化 → 存储

        Args:
            file_path: 文件路径
            file_id: 文件唯一标识

        Returns:
            int: 生成的文本块数量
        """
        try:
            # 1. 更新状态为解析中
            update_file_metadata(file_id, status="parsing")
            logger.info(f"开始解析文件: {file_id}")

            # 2. 解析文档
            documents = document_parser.parse(file_path)
            if not documents:
                update_file_metadata(file_id, status="failed", error_message="文档解析结果为空")
                return 0

            # 3. 更新状态为向量化中
            update_file_metadata(file_id, status="vectorizing")
            logger.info(f"开始向量化文件: {file_id}, 文档块数: {len(documents)}")

            # 4. 向量化并存储
            chunk_count = vectorizer_service.vectorize_documents(documents, file_id)

            # 5. 更新状态为完成
            update_file_metadata(file_id, status="completed", chunk_count=chunk_count)
            logger.info(f"文件处理完成: {file_id}, 文本块数: {chunk_count}")

            return chunk_count

        except Exception as e:
            error_msg = str(e)
            logger.error(f"文件处理失败: {file_id}, 错误: {error_msg}")
            update_file_metadata(file_id, status="failed", error_message=error_msg)
            raise

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """
        语义搜索

        Args:
            query: 查询文本
            top_k: 返回结果数量

        Returns:
            list[dict]: 搜索结果
        """
        return vectorizer_service.search(query, top_k)

    def delete_file(self, file_id: str) -> bool:
        """
        删除文件及其向量数据

        Args:
            file_id: 文件ID

        Returns:
            bool: 是否删除成功
        """
        file_info = get_file_metadata(file_id)
        if not file_info:
            return False

        # 1. 删除向量数据
        vectorizer_service.delete_by_file_id(file_id)

        # 2. 删除物理文件
        filename = file_info.get("filename", "")
        file_path = UPLOAD_DIR / f"{file_id}_{filename}"
        if file_path.exists():
            os.remove(file_path)
            logger.info(f"已删除物理文件: {file_path}")

        # 3. 删除元数据
        delete_file_metadata(file_id)
        logger.info(f"文件删除完成: {file_id}")

        return True

    def get_stats(self) -> dict:
        """获取知识库统计信息"""
        files = get_all_files_metadata()
        vector_stats = vectorizer_service.get_stats()

        # 统计各类型文件数量
        file_types = {}
        completed_count = 0
        for f in files:
            ft = f.get("file_type", "unknown")
            file_types[ft] = file_types.get(ft, 0) + 1
            if f.get("status") == "completed":
                completed_count += 1

        # 计算存储空间
        upload_size = get_directory_size(UPLOAD_DIR)
        chroma_size = get_directory_size(CHROMA_DIR)
        total_size = upload_size + chroma_size

        return {
            "total_files": len(files),
            "completed_files": completed_count,
            "total_chunks": vector_stats.get("total_chunks", 0),
            "file_types": file_types,
            "storage_size": format_file_size(total_size),
        }

    def reset(self) -> None:
        """重置知识库：删除所有文件和向量数据"""
        # 1. 重置向量库
        vectorizer_service.reset()

        # 2. 删除所有上传文件
        if UPLOAD_DIR.exists():
            for f in UPLOAD_DIR.iterdir():
                if f.is_file():
                    os.remove(f)

        logger.info("知识库已完全重置")


# 全局服务实例
knowledge_base_service = KnowledgeBaseService()
