<div align="center">

# 🧠 Yuan-RAG

**企业级知识管理平台**

*基于 RAG (Retrieval-Augmented Generation) 构建，让知识触手可及*

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-0.6-FF6B35?style=flat-square)](https://www.trychroma.com)
[![LangChain](https://img.shields.io/badge/LangChain-0.3-1C3C3C?style=flat-square)](https://langchain.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

</div>

---

## 📖 项目简介

**Yuan-RAG** 是一个基于 **RAG（检索增强生成）** 技术的企业级知识管理平台。用户可以上传各类文档，平台会自动完成文档解析、文本分割和向量化，构建语义知识库，支持通过**自然语言**进行智能检索和问答。

> 向量化使用通义千问（DashScope）Embedding 模型，LLM 使用 OpenAI GPT，向量库采用本地持久化的 ChromaDB。

---

## ✨ 核心功能

| 功能模块 | 说明 |
|---------|------|
| 📤 **文件上传** | 支持 PDF、DOCX、TXT、Markdown，支持拖拽批量上传，最大 50MB |
| 🔄 **智能解析** | 自动识别文件类型并解析，PDF 按页提取，DOCX 按段落解析，自动检测编码 |
| 🧩 **文本向量化** | 使用通义千问 `text-embedding-v3` 向量化，LangChain 递归分割（含中文分隔符）|
| 🔍 **语义检索** | 基于余弦相似度的向量检索，返回最相关的文档片段和相关度评分 |
| 💬 **智能问答** | RAG 问答流程：检索上下文 → 构建 Prompt → GPT 生成 → 标注引用来源 |
| 📊 **知识库管理** | 文件列表、状态追踪、单文件删除、知识库一键重置 |

---

## 🏗️ 系统架构

```
用户界面 (SPA)
    │
    ▼
FastAPI 后端
    ├── POST /api/upload          # 文件上传
    ├── GET  /api/files           # 文件列表
    ├── POST /api/knowledge/search # 语义搜索
    ├── GET  /api/knowledge/stats  # 统计信息
    └── POST /api/chat            # 智能问答
    │
    ├── document_parser   ──→  PDF / DOCX / TXT / MD 解析
    ├── vectorizer        ──→  文本分割 + DashScope Embedding + ChromaDB
    ├── knowledge_base    ──→  向量检索管理
    └── qa_engine         ──→  RAG Prompt 构建 + OpenAI LLM
```

**RAG 问答流程：**
```
用户提问 → [DashScope] 问题向量化 → [ChromaDB] Top-K 语义检索
    → 构建 RAG Prompt（系统指令 + 检索上下文 + 问题）
    → [OpenAI GPT] 生成回答 → 返回答案 + 引用来源
```

---

## 🛠️ 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 后端框架 | FastAPI + Uvicorn | 0.115 |
| RAG 编排 | LangChain | 0.3 |
| Embedding | 通义千问 DashScope `text-embedding-v3` | 最新 |
| 大语言模型 | OpenAI GPT (`gpt-4o-mini` 可配置) | 最新 |
| 向量数据库 | ChromaDB（本地持久化） | 0.6 |
| 文档解析 | PyPDF2 / python-docx / chardet | - |
| 前端 | HTML5 + Vanilla CSS + JavaScript (SPA) | - |
| 配置管理 | pydantic-settings + python-dotenv | - |

---

## 📂 项目结构

```
Yuan-RAG/
├── main.py                         # FastAPI 应用入口
├── config.py                       # 配置管理（环境变量加载）
├── requirements.txt                # Python 依赖
├── .env.example                    # 环境变量配置模板 ← 复制为 .env 后填写
│
├── app/                            # 后端核心模块
│   ├── api/
│   │   ├── upload.py               # 文件上传 API
│   │   ├── knowledge.py            # 知识库管理 API（搜索/统计/重置）
│   │   └── chat.py                 # RAG 问答 API
│   ├── services/
│   │   ├── document_parser.py      # 多格式文档解析服务
│   │   ├── vectorizer.py           # 向量化服务（DashScope + ChromaDB）
│   │   ├── knowledge_base.py       # 知识库管理（文件处理编排）
│   │   └── qa_engine.py            # RAG 问答引擎
│   ├── models/schemas.py           # Pydantic 数据模型定义
│   └── utils/file_utils.py         # 文件元数据工具
│
├── frontend/                       # 前端界面（SPA）
│   ├── index.html                  # 主页面
│   ├── css/style.css               # 暗色主题设计系统
│   └── js/app.js                   # 路由/上传/搜索/问答逻辑
│
├── storage/                        # 数据存储（自动创建，已 gitignore）
│   ├── uploads/                    # 上传文件存储
│   └── chroma_db/                  # ChromaDB 向量数据持久化
│
└── docs/                           # 项目文档
    ├── README.md                   # 详细使用说明
    ├── API_REFERENCE.md            # API 接口文档
    └── ARCHITECTURE.md             # 架构设计说明
```

---

## 🚀 快速开始

### 环境要求

- Python **3.10+**
- 通义千问 DashScope API Key（[申请地址](https://dashscope.console.aliyun.com/)）
- OpenAI API Key（[申请地址](https://platform.openai.com/api-keys)）

### 1. 克隆并安装依赖

```bash
git clone https://github.com/your-org/Yuan-RAG.git
cd Yuan-RAG

# 创建虚拟环境（推荐）
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux / macOS

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
# 复制配置模板
copy .env.example .env      # Windows
# cp .env.example .env      # Linux / macOS
```

编辑 `.env` 文件，填入你的 API Key：

```env
# 通义千问 Embedding（必填）
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxx

# OpenAI LLM（必填）
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx

# 可选：如使用代理或国内中转 OpenAI
# OPENAI_BASE_URL=https://your-proxy.com/v1

# 可选：调整模型和参数
# LLM_MODEL=gpt-4o
# EMBEDDING_MODEL=text-embedding-v3
# CHUNK_SIZE=1000
# TOP_K=5
```

### 3. 启动服务

```bash
python main.py
```

服务启动后访问：

| 地址 | 说明 |
|------|------|
| http://localhost:8000 | 🖥️ 前端界面 |
| http://localhost:8000/docs | 📄 Swagger API 文档 |
| http://localhost:8000/redoc | 📘 ReDoc API 文档 |

---

## 💡 使用指南

### 步骤一：上传文档
在 **文件管理** 页面，将 PDF/DOCX/TXT/Markdown 文件拖入上传区域，或点击「选择文件」按钮。系统会自动完成解析和向量化（状态变为「已完成」）。

### 步骤二：语义检索
在 **知识检索** 页面输入关键词，系统会返回最相关的文档片段，并显示相关度评分。

### 步骤三：智能问答
在 **智能问答** 页面用自然语言提问，系统会从知识库中检索相关内容，结合 GPT 生成准确回答，并标注引用来源（文件名和页码）。

---

## ⚙️ 配置参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `DASHSCOPE_API_KEY` | — | 通义千问 API Key（必填）|
| `OPENAI_API_KEY` | — | OpenAI API Key（必填）|
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | OpenAI 接口地址（可配置代理）|
| `EMBEDDING_MODEL` | `text-embedding-v3` | DashScope Embedding 模型 |
| `LLM_MODEL` | `gpt-4o-mini` | OpenAI LLM 模型 |
| `CHUNK_SIZE` | `1000` | 文本分割块大小（字符数）|
| `CHUNK_OVERLAP` | `200` | 文本分割重叠大小（字符数）|
| `TOP_K` | `5` | 检索返回的最大文档片段数 |
| `PORT` | `8000` | 服务监听端口 |

---

## 📚 相关文档

- [详细使用说明](docs/README.md)
- [API 接口文档](docs/API_REFERENCE.md)
- [架构设计说明](docs/ARCHITECTURE.md)

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 License

[MIT License](LICENSE)
