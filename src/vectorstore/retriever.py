from typing import Dict, Any, List, Optional, Tuple
from src.vectorstore.chroma_store import get_vector_store_manager
from src.models.embeddings import get_reranker_model
from config.settings import get_settings
import logging

logger = logging.getLogger(__name__)


class HybridRetriever:
    """混合检索器：双路召回 + Rerank"""

    def __init__(self, domain: str):
        self.settings = get_settings()
        self.domain = domain
        self.vector_store_manager = get_vector_store_manager()
        self.vector_store = self.vector_store_manager.get_store(domain)
        self.reranker = get_reranker_model()
        logger.info(f"HybridRetriever initialized for domain: {domain}")

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        执行混合检索
        1. 向量召回（粗排）
        2. Rerank精排
        """
        try:
            # Step 1: 向量召回
            top_k_retrieval = top_k or self.settings.TOP_K_RETRIEVAL
            vector_results = self.vector_store.query(
                query_text=query,
                n_results=top_k_retrieval,
                where=filters
            )

            if not vector_results['documents'][0]:
                logger.warning(f"No documents found for query: {query}")
                return []

            # 提取文档和元数据
            documents = vector_results['documents'][0]
            metadatas = vector_results['metadatas'][0] if vector_results['metadatas'] else [{}] * len(documents)
            distances = vector_results['distances'][0]

            # Step 2: Rerank精排
            top_k_rerank = self.settings.TOP_K_RERANK
            rerank_results = self.reranker.rerank(
                query=query,
                documents=documents,
                top_k=top_k_rerank
            )

            # 构建最终结果
            final_results = []
            for idx, score in rerank_results:
                result = {
                    "content": documents[idx],
                    "metadata": metadatas[idx],
                    "vector_distance": distances[idx],
                    "rerank_score": float(score),
                    "source": self.domain
                }
                final_results.append(result)

            logger.info(
                f"Retrieved {len(final_results)} documents for query: {query[:50]}..."
            )
            return final_results

        except Exception as e:
            logger.error(f"Error in hybrid retrieval: {e}")
            raise

    def retrieve_with_threshold(
        self,
        query: str,
        score_threshold: Optional[float] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """带阈值过滤的检索"""
        results = self.retrieve(query, **kwargs)

        threshold = score_threshold or self.settings.SIMILARITY_THRESHOLD
        filtered_results = [
            r for r in results
            if r['rerank_score'] >= threshold
        ]

        logger.info(
            f"Filtered {len(results)} -> {len(filtered_results)} "
            f"documents with threshold {threshold}"
        )
        return filtered_results


def get_retriever(domain: str) -> HybridRetriever:
    """获取指定领域的检索器"""
    return HybridRetriever(domain)