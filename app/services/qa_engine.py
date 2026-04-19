"""
Yuan-RAG 问答引擎
基于 RAG 的智能问答：检索相关文档 → 构建 Prompt → 调用 LLM 生成回答
"""

import logging

from openai import OpenAI

from app.services.knowledge_base import knowledge_base_service
from config import settings

logger = logging.getLogger(__name__)

# RAG 系统 Prompt 模板
SYSTEM_PROMPT = """你是一个专业的企业知识管理助手。你的任务是根据提供的知识库内容，准确、专业地回答用户的问题。

请遵循以下规则：
1. **基于事实**：只根据提供的参考资料来回答问题，不要编造信息。
2. **标注来源**：在回答中引用相关的来源文档。
3. **诚实坦率**：如果提供的资料中没有相关信息，请明确告知用户，不要猜测。
4. **条理清晰**：使用结构化的方式组织回答，适当使用列表、分点等格式。
5. **语言匹配**：使用与用户提问相同的语言来回答。

如果知识库中完全没有与问题相关的内容，请回答："抱歉，当前知识库中未找到与您问题相关的信息。建议您上传相关文档后再试。"
"""

CONTEXT_TEMPLATE = """
## 参考资料

以下是从知识库中检索到的与问题相关的内容：

{context}

---

## 用户问题

{question}
"""


class QAEngine:
    """RAG 问答引擎"""

    def __init__(self):
        self.client = OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )

    def ask(self, question: str, top_k: int = 5) -> dict:
        """
        RAG 问答

        Args:
            question: 用户问题
            top_k: 检索文档数量

        Returns:
            dict: 包含 answer、sources、model 的响应
        """
        # 1. 检索相关文档
        logger.info(f"开始检索相关文档，问题: {question[:50]}...")
        search_results = knowledge_base_service.search(question, top_k)

        # 2. 构建上下文
        context = self._build_context(search_results)

        # 3. 构建 Prompt
        user_message = CONTEXT_TEMPLATE.format(
            context=context if context else "（知识库暂无相关内容）",
            question=question,
        )

        # 4. 调用 LLM
        logger.info(f"调用 LLM ({settings.llm_model}) 生成回答...")
        try:
            response = self.client.chat.completions.create(
                model=settings.llm_model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.3,
                max_tokens=2000,
            )
            answer = response.choices[0].message.content
        except Exception as e:
            logger.error(f"LLM 调用失败: {e}")
            raise RuntimeError(f"LLM 调用失败: {e}")

        # 5. 构建引用来源
        sources = []
        for result in search_results:
            sources.append({
                "source": result["source"],
                "page": result.get("page"),
                "content": result["content"][:200] + "..." if len(result["content"]) > 200 else result["content"],
                "score": result["score"],
            })

        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "model": settings.llm_model,
        }

    @staticmethod
    def _build_context(search_results: list[dict]) -> str:
        """将搜索结果格式化为上下文文本"""
        if not search_results:
            return ""

        context_parts = []
        for i, result in enumerate(search_results, 1):
            source = result["source"]
            page = result.get("page")
            page_info = f"，第{page}页" if page else ""
            score = result["score"]

            context_parts.append(
                f"### 参考 {i}（来源：{source}{page_info}，相关度：{score:.2f}）\n\n"
                f"{result['content']}\n"
            )

        return "\n".join(context_parts)


# 全局问答引擎实例
qa_engine = QAEngine()
