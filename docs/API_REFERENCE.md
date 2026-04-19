# Yuan-RAG API 接口文档

## 基础信息

- **Base URL**: `http://localhost:8000`
- **交互式文档**: `http://localhost:8000/docs` (Swagger UI)

---

## 📤 文件管理

### 上传文件

`POST /api/upload`

上传一个或多个文件到知识库，自动完成解析和向量化。

**请求**: `multipart/form-data`

| 参数 | 类型 | 说明 |
|------|------|------|
| `files` | File[] | 上传的文件列表 |

**支持格式**: PDF, DOCX, TXT, Markdown  
**大小限制**: 单文件 50MB

**响应示例**:
```json
{
    "success": true,
    "message": "成功处理 2 个文件",
    "files": [
        {
            "file_id": "a1b2c3d4e5f6",
            "filename": "报告.pdf",
            "file_type": "pdf",
            "file_size": 1024000,
            "status": "completed",
            "chunk_count": 15,
            "upload_time": "2025-01-01T12:00:00"
        }
    ]
}
```

### 获取文件列表

`GET /api/files`

### 删除文件

`DELETE /api/files/{file_id}`

---

## 🔍 知识检索

### 语义搜索

`POST /api/knowledge/search`

```json
{ "query": "项目进展情况", "top_k": 5 }
```

**响应**:
```json
{
    "query": "项目进展情况",
    "total": 3,
    "results": [
        {
            "content": "项目一期已完成...",
            "source": "报告.pdf",
            "page": 5,
            "score": 0.8523,
            "chunk_id": "a1b2c3_0"
        }
    ]
}
```

### 知识库统计

`GET /api/knowledge/stats`

### 重置知识库

`DELETE /api/knowledge/reset`

---

## 💬 智能问答

### RAG 问答

`POST /api/chat`

```json
{ "question": "项目的主要目标是什么？", "top_k": 5 }
```

**响应**:
```json
{
    "question": "项目的主要目标是什么？",
    "answer": "根据知识库中的文档...",
    "sources": [
        {
            "source": "计划书.docx",
            "page": null,
            "content": "项目目标：...",
            "score": 0.8912
        }
    ],
    "model": "gpt-4o-mini"
}
```
