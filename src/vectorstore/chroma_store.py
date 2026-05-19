import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
from config.settings import get_settings
from src.models.embeddings import get_embedding_model
import logging
import json

logger = logging.getLogger(__name__)


class ChromaVectorStore:
    """Chroma向量数据库管理"""

    def __init__(self, collection_name: str):
        self.settings = get_settings()
        self.collection_name = collection_name
        self.embedding_model = get_embedding_model()

        # 初始化Chroma客户端
        self.client = chromadb.PersistentClient(
            path=self.settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        # 获取或创建集合
        try:
            self.collection = self.client.get_collection(name=collection_name)
            logger.info(f"Loaded existing collection: {collection_name}")
        except Exception:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
            logger.info(f"Created new collection: {collection_name}")

    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None
    ) -> None:
        """添加文档到向量库"""
        try:
            # 生成嵌入向量
            embeddings = self.embedding_model.encode_documents(documents)

            # 生成ID（如果未提供）
            if ids is None:
                ids = [f"doc_{i}" for i in range(len(documents))]

            # 添加到集合
            self.collection.add(
                embeddings=embeddings.tolist(),
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            logger.info(f"Added {len(documents)} documents to {self.collection_name}")

        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            raise

    def query(
        self,
        query_text: str,
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """查询向量库"""
        try:
            # 生成查询向量
            query_embedding = self.embedding_model.encode_query(query_text)

            # 执行查询
            results = self.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=n_results,
                where=where,
                include=["documents", "metadatas", "distances"]
            )

            return results

        except Exception as e:
            logger.error(f"Error querying vector store: {e}")
            raise

    def delete_collection(self) -> None:
        """删除集合"""
        try:
            self.client.delete_collection(name=self.collection_name)
            logger.info(f"Deleted collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            raise

    def get_collection_stats(self) -> Dict[str, Any]:
        """获取集合统计信息"""
        return {
            "name": self.collection_name,
            "count": self.collection.count(),
            "metadata": self.collection.metadata
        }

    def delete_by_id_prefix(self, prefix: str) -> int:
        """按文档 ID 前缀批量删除文档"""
        try:
            # 获取所有文档 ID
            all_ids = self.collection.get(include=[])["ids"]
            matched_ids = [doc_id for doc_id in all_ids if doc_id.startswith(prefix)]
            if matched_ids:
                self.collection.delete(ids=matched_ids)
                logger.info(f"Deleted {len(matched_ids)} documents with prefix: {prefix}")
            return len(matched_ids)
        except Exception as e:
            logger.error(f"Error deleting documents by prefix {prefix}: {e}")
            raise

    def list_documents(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """查询文档 ID、内容摘要和元数据"""
        try:
            result = self.collection.get(
                include=["documents", "metadatas"],
                limit=limit,
                offset=offset
            )
            docs = []
            for i, doc_id in enumerate(result["ids"]):
                content = result["documents"][i] if result["documents"] else ""
                metadata = result["metadatas"][i] if result["metadatas"] else {}
                docs.append({
                    "id": doc_id,
                    "content_preview": content[:100] + "..." if len(content) > 100 else content,
                    "source_file": metadata.get("source_file", ""),
                    "doc_type": metadata.get("doc_type", ""),
                    "metadata": metadata
                })
            return docs
        except Exception as e:
            logger.error(f"Error listing documents: {e}")
            raise


class VectorStoreManager:
    """向量库管理器"""

    def __init__(self):
        self.settings = get_settings()
        self.ecommerce_store = ChromaVectorStore(
            self.settings.CHROMA_COLLECTION_ECOMMERCE
        )
        self.advertising_store = ChromaVectorStore(
            self.settings.CHROMA_COLLECTION_ADVERTISING
        )
        logger.info("VectorStoreManager initialized")

    def get_store(self, domain: str) -> ChromaVectorStore:
        """根据领域获取对应的向量库"""
        if domain == "ecommerce":
            return self.ecommerce_store
        elif domain == "advertising":
            return self.advertising_store
        else:
            raise ValueError(f"Unknown domain: {domain}")


# 全局单例
_vector_store_manager: Optional[VectorStoreManager] = None


def get_vector_store_manager() -> VectorStoreManager:
    """获取向量库管理器单例"""
    global _vector_store_manager
    if _vector_store_manager is None:
        _vector_store_manager = VectorStoreManager()
    return _vector_store_manager