"""
Yuan-RAG 文件上传 API
处理文件上传、文件列表查询和文件删除
"""

import logging
import os
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.models.schemas import (
    FileUploadResponse, FileListResponse, FileDeleteResponse, FileInfo, FileStatus,
)
from app.services.knowledge_base import knowledge_base_service
from app.utils.file_utils import (
    generate_file_id, get_file_extension, is_supported_file,
    add_file_metadata, get_all_files_metadata,
)
from config import UPLOAD_DIR

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["文件管理"])

# 最大文件大小：50MB
MAX_FILE_SIZE = 50 * 1024 * 1024


@router.post("/upload", response_model=FileUploadResponse, summary="上传文件")
async def upload_files(files: list[UploadFile] = File(..., description="上传的文件列表")):
    """
    上传一个或多个文件到知识库。

    支持的文件类型：PDF, DOCX, TXT, Markdown
    最大文件大小：50MB
    """
    if not files:
        raise HTTPException(status_code=400, detail="请至少上传一个文件")

    uploaded_files = []
    errors = []

    for file in files:
        try:
            # 1. 验证文件类型
            if not is_supported_file(file.filename):
                errors.append(f"{file.filename}: 不支持的文件类型")
                continue

            # 2. 读取文件内容
            content = await file.read()

            # 3. 验证文件大小
            if len(content) > MAX_FILE_SIZE:
                errors.append(f"{file.filename}: 文件大小超过 50MB 限制")
                continue

            # 4. 生成文件 ID 并保存文件
            file_id = generate_file_id()
            file_ext = get_file_extension(file.filename)
            save_filename = f"{file_id}_{file.filename}"
            save_path = UPLOAD_DIR / save_filename

            with open(save_path, "wb") as f:
                f.write(content)

            # 5. 添加文件元数据
            file_info = add_file_metadata(
                file_id=file_id,
                filename=file.filename,
                file_type=file_ext,
                file_size=len(content),
                status="uploading",
            )

            # 6. 异步处理文件（解析 + 向量化）
            try:
                chunk_count = knowledge_base_service.process_file(
                    str(save_path), file_id
                )
                file_info["status"] = "completed"
                file_info["chunk_count"] = chunk_count
            except Exception as e:
                file_info["status"] = "failed"
                file_info["error_message"] = str(e)
                logger.error(f"文件处理失败 {file.filename}: {e}")

            uploaded_files.append(FileInfo(**file_info))

        except Exception as e:
            errors.append(f"{file.filename}: {str(e)}")
            logger.error(f"上传文件失败 {file.filename}: {e}")

    # 构建响应
    message_parts = []
    if uploaded_files:
        success_count = sum(1 for f in uploaded_files if f.status == FileStatus.COMPLETED)
        message_parts.append(f"成功处理 {success_count} 个文件")
    if errors:
        message_parts.append(f"失败 {len(errors)} 个: {'; '.join(errors)}")

    return FileUploadResponse(
        success=len(uploaded_files) > 0,
        message=", ".join(message_parts) or "未处理任何文件",
        files=uploaded_files,
    )


@router.get("/files", response_model=FileListResponse, summary="获取文件列表")
async def list_files():
    """获取已上传的所有文件列表"""
    files_data = get_all_files_metadata()
    files = [FileInfo(**f) for f in files_data]
    return FileListResponse(total=len(files), files=files)


@router.delete("/files/{file_id}", response_model=FileDeleteResponse, summary="删除文件")
async def delete_file(file_id: str):
    """删除指定文件及其向量数据"""
    success = knowledge_base_service.delete_file(file_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"文件未找到: {file_id}")

    return FileDeleteResponse(success=True, message=f"文件 {file_id} 已删除")
