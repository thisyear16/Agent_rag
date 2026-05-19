from abc import ABC, abstractmethod
from typing import Dict, Any, List, Generator
from src.models.llm_client import get_llm_client
from src.vectorstore.retriever import HybridRetriever
import logging

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Agent基类"""

    def __init__(self, domain: str):
        self.domain = domain
        self.llm = get_llm_client()
        self.retriever = HybridRetriever(domain)
        logger.info(f"BaseAgent initialized for domain: {domain}")

    @abstractmethod
    def get_system_prompt(self) -> str:
        """获取系统提示词"""
        pass

    def retrieve_context(self, query: str, top_k: int = 3) -> tuple[str, List[Dict]]:
        """检索相关上下文"""
        try:
            # 执行检索
            results = self.retriever.retrieve_with_threshold(
                query=query,
                top_k=top_k
            )

            if not results:
                logger.warning(f"No relevant documents found for: {query}")
                return "暂无相关知识库内容。", []

            # 构建上下文
            context_parts = []
            for i, doc in enumerate(results, 1):
                context_parts.append(
                    f"[文档{i}]\n{doc['content']}\n"
                    f"(相关性分数: {doc['rerank_score']:.3f})"
                )

            context = "\n\n".join(context_parts)
            return context, results

        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return "检索过程出错。", []

    def generate_response(
        self,
        query: str,
        context: str,
        **kwargs
    ) -> str:
        """生成响应"""
        try:
            # 构建完整提示词
            system_prompt = self.get_system_prompt()
            full_prompt = system_prompt.format(
                context=context,
                query=query
            )

            # 调用LLM生成
            response = self.llm.generate(
                prompt=full_prompt,
                **kwargs
            )

            return response

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "生成回答时出错，请稍后重试。"

    def process(self, query: str, session_id: str) -> Dict[str, Any]:
        """处理用户查询的完整流程"""
        try:
            # 1. 检索上下文
            context, retrieved_docs = self.retrieve_context(query)

            # 2. 生成响应
            answer = self.generate_response(query, context)

            return {
                "answer": answer,
                "context": context,
                "retrieved_docs": retrieved_docs,
                "session_id": session_id,
                "agent_type": self.domain
            }

        except Exception as e:
            logger.error(f"Error in agent processing: {e}")
            return {
                "answer": "处理您的请求时遇到问题，请稍后重试。",
                "error": str(e)
            }

    def stream_process(
        self,
        query: str,
        session_id: str
    ) -> Generator[Dict[str, Any], None, None]:
        """流式处理用户查询，先返回检索元数据，再逐 token 生成回答"""
        try:
            # 1. 检索上下文（同步完成）
            context, retrieved_docs = self.retrieve_context(query)

            # 先 yield 检索结果元数据
            yield {
                "type": "retrieval",
                "retrieved_docs": retrieved_docs,
                "context": context,
                "agent_type": self.domain
            }

            # 2. 流式生成响应
            system_prompt = self.get_system_prompt()
            full_prompt = system_prompt.format(
                context=context,
                query=query
            )

            # 使用 chat 接口流式输出
            messages = [{"role": "user", "content": full_prompt}]
            full_answer = ""
            for token in self.llm.stream_chat(messages=messages):
                full_answer += token
                yield {
                    "type": "token",
                    "token": token,
                    "answer_so_far": full_answer
                }

            # 3. 最终 yield 完整结果
            yield {
                "type": "done",
                "answer": full_answer,
                "retrieved_docs": retrieved_docs,
                "session_id": session_id,
                "agent_type": self.domain
            }

        except Exception as e:
            logger.error(f"Error in stream processing: {e}")
            yield {
                "type": "error",
                "answer": "处理您的请求时遇到问题，请稍后重试。",
                "error": str(e)
            }