# Yuan-RAG 企业级知识管理平台

基于 **RAG (Retrieval-Augmented Generation)** 的企业级知识管理平台，支持文件上传、解析和向量化，构建知识库并通过自然语言进行检索和智能问答。

## ✨ 核心功能

| 功能 | 说明 |
|------|------|
| **📤 文件管理** | 支持 PDF、DOCX、TXT、Markdown 文件上传，拖拽上传 |
| **🔄 解析向量化** | 自动解析文档内容，使用通义千问 Embedding 进行向量化 |
| **🔍 知识检索** | 基于语义理解的智能检索，返回最相关的文档片段 |
| **💬 智能问答** | RAG 驱动的问答系统，回答基于知识库内容并标注来源 |

## 🛠 技术栈

- **后端框架**: FastAPI (Python)
- **向量化**: 通义千问 DashScope Embedding (`text-embedding-v3`)
- **大语言模型**: OpenAI GPT (`gpt-4o-mini`)
- **向量数据库**: ChromaDB (本地持久化)
- **文档解析**: PyPDF2 / python-docx / chardet
- **RAG编排**: LangChain
- **前端**: HTML + CSS + JavaScript (SPA)

## 🚀 快速开始

### 1. 安装依赖

```bash
# 建议使用虚拟环境
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制配置模板
copy .env.example .env

# 编辑 .env 文件，填入 API Key:
# - DASHSCOPE_API_KEY: 通义千问 API Key (用于 Embedding)
# - OPENAI_API_KEY: OpenAI API Key (用于 LLM 问答)
```

**获取 API Key:**
- 通义千问: https://dashscope.console.aliyun.com/
- OpenAI: https://platform.openai.com/api-keys

### 3. 启动服务

```bash
python main.py
```

服务启动后访问：
- **前端界面**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs
- **ReDoc 文档**: http://localhost:8000/redoc

## 📖 使用流程

1. **上传文档** → 在「文件管理」页面上传 PDF/DOCX/TXT/MD 文件
2. **等待处理** → 系统自动解析文档并进行向量化
3. **搜索知识** → 在「知识检索」页面输入关键词进行语义搜索
4. **智能问答** → 在「智能问答」页面用自然语言提问

## 📂 项目结构

```
Yuan-RAG/
├── main.py                 # FastAPI 应用入口
├── config.py               # 配置管理
├── requirements.txt        # 依赖清单
├── .env.example            # 环境变量模板
├── docs/                   # 项目文档
├── app/                    # 后端核心
│   ├── api/                # API 路由
│   │   ├── upload.py       # 文件上传
│   │   ├── knowledge.py    # 知识库管理
│   │   └── chat.py         # 智能问答
│   ├── services/           # 业务逻辑
│   │   ├── document_parser.py  # 文档解析
│   │   ├── vectorizer.py       # 向量化
│   │   ├── knowledge_base.py   # 知识库
│   │   └── qa_engine.py        # 问答引擎
│   ├── models/schemas.py   # 数据模型
│   └── utils/file_utils.py # 工具函数
├── storage/                # 数据存储
│   ├── uploads/            # 上传文件
│   └── chroma_db/          # 向量数据库
└── frontend/               # 前端界面
    ├── index.html
    ├── css/style.css
    └── js/app.js
```

## ⚙️ 配置说明

所有配置通过 `.env` 文件管理，支持的配置项见 `.env.example`。

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `DASHSCOPE_API_KEY` | 通义千问 API Key | - |
| `OPENAI_API_KEY` | OpenAI API Key | - |
| `EMBEDDING_MODEL` | Embedding 模型 | `text-embedding-v3` |
| `LLM_MODEL` | LLM 模型 | `gpt-4o-mini` |
| `CHUNK_SIZE` | 文本分割大小 | `1000` |
| `CHUNK_OVERLAP` | 文本分割重叠 | `200` |
| `TOP_K` | 默认检索数量 | `5` |

## 📄 License

MIT License
