"""
Yuan-RAG 知识库管理 API
提供知识库统计、语义搜索和重置功能
"""

import logging

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    SearchRequest, SearchResponse, SearchResultItem,
    KnowledgeStats, ResetResponse,
)
from app.services.knowledge_base import knowledge_base_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/knowledge", tags=["知识库管理"])


@router.get("/stats", response_model=KnowledgeStats, summary="知识库统计")
async def get_stats():
    """获取知识库统计信息，包括文件数、文本块数、存储空间等"""
    stats = knowledge_base_service.get_stats()
    return KnowledgeStats(**stats)


@router.post("/search", response_model=SearchResponse, summary="语义搜索")
async def search(request: SearchRequest):
    """
    基于语义的知识库搜索。

    使用通义千问 Embedding 将查询文本向量化，
    在 ChromaDB 中进行相似度匹配，返回最相关的文档片段。
    """
    try:
        results = knowledge_base_service.search(request.query, request.top_k)

        items = [SearchResultItem(**r) for r in results]

        return SearchResponse(
            query=request.query,
            total=len(items),
            results=items,
        )
    except Exception as e:
        logger.error(f"搜索失败: {e}")
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


@router.delete("/reset", response_model=ResetResponse, summary="重置知识库")
async def reset_knowledge_base():
    """
    重置知识库：删除所有文件和向量数据。

    ⚠️ 此操作不可逆，请谨慎使用。
    """
    try:
        knowledge_base_service.reset()
        return ResetResponse(success=True, message="知识库已重置，所有数据已清除")
    except Exception as e:
        logger.error(f"重置知识库失败: {e}")
        raise HTTPException(status_code=500, detail=f"重置失败: {str(e)}")
