"""
Yuan-RAG 企业级知识管理平台 — 配置管理模块
使用 pydantic-settings 管理环境变量和应用配置
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


# 项目根目录
BASE_DIR = Path(__file__).resolve().parent

# 存储目录
STORAGE_DIR = BASE_DIR / "storage"
UPLOAD_DIR = STORAGE_DIR / "uploads"
CHROMA_DIR = STORAGE_DIR / "chroma_db"

# 确保存储目录存在
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CHROMA_DIR.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    """应用配置，自动从 .env 文件加载"""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # DashScope (通义千问 Embedding)
    dashscope_api_key: str = ""

    # OpenAI (LLM)
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"

    # 模型配置
    embedding_model: str = "text-embedding-v3"
    llm_model: str = "gpt-4o-mini"

    # 检索配置
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k: int = 5

    # 服务配置
    host: str = "0.0.0.0"
    port: int = 8000


# 全局配置实例
settings = Settings()
