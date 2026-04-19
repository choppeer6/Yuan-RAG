"""
Yuan-RAG 企业级知识管理平台
FastAPI 应用入口
"""

import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import upload, knowledge, chat
from config import settings, BASE_DIR

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("yuan-rag")


@asynccontextmanager
async def lifespan(application: FastAPI):
    """应用生命周期事件"""
    logger.info("=" * 60)
    logger.info("Yuan-RAG 企业级知识管理平台启动")
    logger.info(f"Embedding 模型: {settings.embedding_model} (DashScope)")
    logger.info(f"LLM 模型: {settings.llm_model} (OpenAI)")
    logger.info(f"文本分割: chunk_size={settings.chunk_size}, overlap={settings.chunk_overlap}")
    logger.info(f"检索 Top-K: {settings.top_k}")
    logger.info(f"API 文档: http://localhost:{settings.port}/docs")
    logger.info(f"前端界面: http://localhost:{settings.port}")
    logger.info("=" * 60)
    yield
    logger.info("Yuan-RAG 服务已关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title="Yuan-RAG 企业级知识管理平台",
    description=(
        "基于 RAG (Retrieval-Augmented Generation) 的企业级知识管理平台。\n\n"
        "支持文件上传、解析和向量化，构建知识库并通过自然语言进行检索和智能问答。\n\n"
        "- **向量化**: 通义千问 (DashScope) Embedding\n"
        "- **大语言模型**: OpenAI GPT\n"
        "- **向量数据库**: ChromaDB\n"
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册 API 路由
app.include_router(upload.router)
app.include_router(knowledge.router)
app.include_router(chat.router)

# 挂载前端静态文件
frontend_dir = BASE_DIR / "frontend"
if frontend_dir.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dir), html=True), name="frontend")


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info("=" * 60)
    logger.info("Yuan-RAG 企业级知识管理平台启动")
    logger.info(f"Embedding 模型: {settings.embedding_model} (DashScope)")
    logger.info(f"LLM 模型: {settings.llm_model} (OpenAI)")
    logger.info(f"文本分割: chunk_size={settings.chunk_size}, overlap={settings.chunk_overlap}")
    logger.info(f"检索 Top-K: {settings.top_k}")
    logger.info(f"API 文档: http://localhost:{settings.port}/docs")
    logger.info(f"前端界面: http://localhost:{settings.port}")
    logger.info("=" * 60)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level="info",
    )
