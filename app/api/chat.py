"""
Yuan-RAG 智能问答 API
提供基于 RAG 的智能问答接口
"""

import logging

from fastapi import APIRouter, HTTPException

from app.models.schemas import ChatRequest, ChatResponse, SourceReference
from app.services.qa_engine import qa_engine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["智能问答"])


@router.post("/chat", response_model=ChatResponse, summary="智能问答")
async def chat(request: ChatRequest):
    """
    基于 RAG 的智能问答。

    流程：
    1. 将用户问题通过通义千问 Embedding 向量化
    2. 在 ChromaDB 中检索最相关的文档片段
    3. 将检索结果作为上下文，结合用户问题构建 Prompt
    4. 调用 OpenAI LLM 生成回答
    5. 返回回答内容及引用来源
    """
    try:
        result = qa_engine.ask(request.question, request.top_k)

        sources = [SourceReference(**s) for s in result["sources"]]

        return ChatResponse(
            question=result["question"],
            answer=result["answer"],
            sources=sources,
            model=result["model"],
        )

    except RuntimeError as e:
        logger.error(f"问答失败: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"问答出错: {e}")
        raise HTTPException(status_code=500, detail=f"问答服务异常: {str(e)}")
