"""
Yuan-RAG 文件处理工具
提供文件操作相关的辅助功能
"""

import json
import os
import uuid
from datetime import datetime
from pathlib import Path

from config import UPLOAD_DIR


# 文件元数据存储路径
METADATA_FILE = UPLOAD_DIR / "_metadata.json"


def generate_file_id() -> str:
    """生成唯一文件ID"""
    return str(uuid.uuid4())[:12]


def get_file_extension(filename: str) -> str:
    """获取文件扩展名（小写，不含点）"""
    return Path(filename).suffix.lower().lstrip(".")


def is_supported_file(filename: str) -> bool:
    """检查文件是否是支持的类型"""
    supported = {"pdf", "docx", "txt", "md"}
    ext = get_file_extension(filename)
    return ext in supported


def format_file_size(size_bytes: int) -> str:
    """将字节数格式化为人类可读的文件大小"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def get_directory_size(path: Path) -> int:
    """计算目录总大小（字节）"""
    total = 0
    if path.exists():
        for f in path.rglob("*"):
            if f.is_file():
                total += f.stat().st_size
    return total


# ==================== 文件元数据持久化 ====================

def load_metadata() -> dict:
    """加载文件元数据"""
    if METADATA_FILE.exists():
        try:
            with open(METADATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def save_metadata(metadata: dict) -> None:
    """保存文件元数据"""
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2, default=str)


def add_file_metadata(file_id: str, filename: str, file_type: str,
                      file_size: int, status: str = "uploading") -> dict:
    """添加文件元数据记录"""
    metadata = load_metadata()
    file_info = {
        "file_id": file_id,
        "filename": filename,
        "file_type": file_type,
        "file_size": file_size,
        "status": status,
        "chunk_count": 0,
        "upload_time": datetime.now().isoformat(),
        "error_message": None,
    }
    metadata[file_id] = file_info
    save_metadata(metadata)
    return file_info


def update_file_metadata(file_id: str, **kwargs) -> dict | None:
    """更新文件元数据"""
    metadata = load_metadata()
    if file_id in metadata:
        metadata[file_id].update(kwargs)
        save_metadata(metadata)
        return metadata[file_id]
    return None


def delete_file_metadata(file_id: str) -> bool:
    """删除文件元数据"""
    metadata = load_metadata()
    if file_id in metadata:
        del metadata[file_id]
        save_metadata(metadata)
        return True
    return False


def get_file_metadata(file_id: str) -> dict | None:
    """获取单个文件元数据"""
    metadata = load_metadata()
    return metadata.get(file_id)


def get_all_files_metadata() -> list[dict]:
    """获取所有文件元数据"""
    metadata = load_metadata()
    # 按上传时间倒序排列
    files = list(metadata.values())
    files.sort(key=lambda x: x.get("upload_time", ""), reverse=True)
    return files
