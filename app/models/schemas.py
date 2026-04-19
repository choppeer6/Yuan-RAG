"""
Yuan-RAG 数据模型定义
使用 Pydantic 定义 API 请求/响应的数据结构
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# ==================== 枚举类型 ====================

class FileStatus(str, Enum):
    """文件处理状态"""
    UPLOADING = "uploading"
    PARSING = "parsing"
    VECTORIZING = "vectorizing"
    COMPLETED = "completed"
    FAILED = "failed"


class FileType(str, Enum):
    """支持的文件类型"""
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"
    MD = "md"


# ==================== 文件相关模型 ====================

class FileInfo(BaseModel):
    """文件信息模型"""
    file_id: str = Field(..., description="文件唯一标识")
    filename: str = Field(..., description="原始文件名")
    file_type: str = Field(..., description="文件类型")
    file_size: int = Field(..., description="文件大小 (bytes)")
    status: FileStatus = Field(default=FileStatus.UPLOADING, description="处理状态")
    chunk_count: int = Field(default=0, description="分割后的文本块数量")
    upload_time: datetime = Field(default_factory=datetime.now, description="上传时间")
    error_message: Optional[str] = Field(default=None, description="错误信息")


class FileListResponse(BaseModel):
    """文件列表响应"""
    total: int = Field(..., description="文件总数")
    files: list[FileInfo] = Field(default_factory=list, description="文件列表")


class FileUploadResponse(BaseModel):
    """文件上传响应"""
    success: bool
    message: str
    files: list[FileInfo] = Field(default_factory=list)


class FileDeleteResponse(BaseModel):
    """文件删除响应"""
    success: bool
    message: str


# ==================== 搜索相关模型 ====================

class SearchRequest(BaseModel):
    """搜索请求"""
    query: str = Field(..., min_length=1, max_length=1000, description="搜索查询文本")
    top_k: int = Field(default=5, ge=1, le=20, description="返回结果数量")


class SearchResultItem(BaseModel):
    """单条搜索结果"""
    content: str = Field(..., description="文档内容片段")
    source: str = Field(..., description="来源文件名")
    page: Optional[int] = Field(default=None, description="页码")
    score: float = Field(..., description="相关度分数")
    chunk_id: str = Field(..., description="文本块ID")


class SearchResponse(BaseModel):
    """搜索响应"""
    query: str
    total: int
    results: list[SearchResultItem] = Field(default_factory=list)


# ==================== 问答相关模型 ====================

class ChatRequest(BaseModel):
    """问答请求"""
    question: str = Field(..., min_length=1, max_length=2000, description="用户问题")
    top_k: int = Field(default=5, ge=1, le=20, description="检索文档数量")


class SourceReference(BaseModel):
    """引用来源"""
    source: str = Field(..., description="来源文件名")
    page: Optional[int] = Field(default=None, description="页码")
    content: str = Field(..., description="相关内容片段")
    score: float = Field(..., description="相关度分数")


class ChatResponse(BaseModel):
    """问答响应"""
    question: str
    answer: str
    sources: list[SourceReference] = Field(default_factory=list)
    model: str = Field(..., description="使用的LLM模型")


# ==================== 知识库统计模型 ====================

class KnowledgeStats(BaseModel):
    """知识库统计信息"""
    total_files: int = Field(default=0, description="文件总数")
    total_chunks: int = Field(default=0, description="文本块总数")
    file_types: dict[str, int] = Field(default_factory=dict, description="各类型文件数量")
    storage_size: str = Field(default="0 B", description="存储空间占用")


class ResetResponse(BaseModel):
    """重置知识库响应"""
    success: bool
    message: str
