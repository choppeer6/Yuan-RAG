"""
Yuan-RAG 文档解析服务
支持 PDF、DOCX、TXT、Markdown 等格式的文档解析
"""

import logging
from pathlib import Path

import chardet

logger = logging.getLogger(__name__)


class DocumentParser:
    """统一文档解析器，根据文件类型自动选择解析策略"""

    SUPPORTED_TYPES = {"pdf", "docx", "txt", "md"}

    def parse(self, file_path: str) -> list[dict]:
        """
        解析文档，返回文本内容列表

        Args:
            file_path: 文件路径

        Returns:
            list[dict]: 每个元素包含 {"text": str, "page": int|None, "source": str}
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")

        ext = path.suffix.lower().lstrip(".")
        source = path.name

        if ext == "pdf":
            return self._parse_pdf(path, source)
        elif ext == "docx":
            return self._parse_docx(path, source)
        elif ext in ("txt", "md"):
            return self._parse_text(path, source)
        else:
            raise ValueError(f"不支持的文件类型: {ext}")

    def _parse_pdf(self, path: Path, source: str) -> list[dict]:
        """解析 PDF 文件，按页提取文本"""
        try:
            from PyPDF2 import PdfReader

            reader = PdfReader(str(path))
            documents = []

            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text and text.strip():
                    cleaned = self._clean_text(text)
                    if cleaned:
                        documents.append({
                            "text": cleaned,
                            "page": i + 1,
                            "source": source,
                        })

            logger.info(f"PDF 解析完成: {source}, 共 {len(documents)} 页有效内容")
            return documents

        except Exception as e:
            logger.error(f"PDF 解析失败: {source}, 错误: {e}")
            raise RuntimeError(f"PDF 解析失败: {e}")

    def _parse_docx(self, path: Path, source: str) -> list[dict]:
        """解析 DOCX 文件，按段落提取文本"""
        try:
            from docx import Document

            doc = Document(str(path))
            paragraphs = []
            current_text = []

            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    current_text.append(text)
                elif current_text:
                    # 遇到空段落时，将累积的段落合并为一个文档块
                    combined = "\n".join(current_text)
                    if len(combined) > 50:  # 过滤过短的内容
                        paragraphs.append({
                            "text": self._clean_text(combined),
                            "page": None,
                            "source": source,
                        })
                    current_text = []

            # 处理最后一批段落
            if current_text:
                combined = "\n".join(current_text)
                if len(combined) > 20:
                    paragraphs.append({
                        "text": self._clean_text(combined),
                        "page": None,
                        "source": source,
                    })

            # 如果按段落分割后内容太少，回退为整体处理
            if not paragraphs:
                full_text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
                if full_text.strip():
                    paragraphs.append({
                        "text": self._clean_text(full_text),
                        "page": None,
                        "source": source,
                    })

            logger.info(f"DOCX 解析完成: {source}, 共 {len(paragraphs)} 个文本块")
            return paragraphs

        except Exception as e:
            logger.error(f"DOCX 解析失败: {source}, 错误: {e}")
            raise RuntimeError(f"DOCX 解析失败: {e}")

    def _parse_text(self, path: Path, source: str) -> list[dict]:
        """解析纯文本文件（TXT / Markdown）"""
        try:
            # 自动检测编码
            with open(path, "rb") as f:
                raw = f.read()
            detected = chardet.detect(raw)
            encoding = detected.get("encoding", "utf-8") or "utf-8"

            text = raw.decode(encoding, errors="replace")
            cleaned = self._clean_text(text)

            if not cleaned:
                return []

            documents = [{
                "text": cleaned,
                "page": None,
                "source": source,
            }]

            logger.info(f"文本文件解析完成: {source}, 字符数: {len(cleaned)}")
            return documents

        except Exception as e:
            logger.error(f"文本文件解析失败: {source}, 错误: {e}")
            raise RuntimeError(f"文本文件解析失败: {e}")

    @staticmethod
    def _clean_text(text: str) -> str:
        """清洗文本内容"""
        # 去除多余空白行
        lines = text.splitlines()
        cleaned_lines = []
        prev_empty = False

        for line in lines:
            stripped = line.strip()
            if not stripped:
                if not prev_empty:
                    cleaned_lines.append("")
                    prev_empty = True
            else:
                cleaned_lines.append(stripped)
                prev_empty = False

        result = "\n".join(cleaned_lines).strip()
        return result


# 全局解析器实例
document_parser = DocumentParser()
