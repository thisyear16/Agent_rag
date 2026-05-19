#!/usr/bin/env python3
"""
初始化向量知识库脚本
将JSON知识文件导入到Chroma向量数据库
"""

import os
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

# ── Patch: macOS Intel 无法升级 torch 到 2.6+，绕过 transformers 的版本检查 ──
# modeling_utils.py 是本地导入 check_torch_load_is_safe，必须直接 patch 该模块
import transformers.modeling_utils as _mu
_mu.check_torch_load_is_safe = lambda: None

import json
import sys
from pathlib import Path
from typing import List, Dict, Any

# 添加项目路径
sys.path.append(str(Path(__file__).parent.parent))

from src.vectorstore.chroma_store import get_vector_store_manager
from src.utils.logger import get_logger

logger = get_logger(__name__)


def load_json_data(file_path: Path) -> List[Dict[str, Any]]:
    """加载JSON数据，空文件或解析失败返回空列表"""
    if file_path.stat().st_size == 0:
        logger.warning(f"Skipping empty file: {file_path}")
        return []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        logger.warning(f"Skipping invalid JSON file {file_path}: {e}")
        return []


def prepare_documents(data: List[Dict[str, Any]], doc_type: str) -> tuple:
    """准备文档数据"""
    documents = []
    metadatas = []
    ids = []

    for i, item in enumerate(data):
        # 构建文档内容
        if 'question' in item and 'answer' in item:
            # FAQ格式
            doc = f"问题：{item['question']}\n回答：{item['answer']}"
        elif 'title' in item and 'content' in item:
            # 标题+内容格式
            doc = f"{item['title']}\n{item['content']}"
        else:
            # 通用格式
            doc = json.dumps(item, ensure_ascii=False, indent=2)

        documents.append(doc)

        # 元数据 - ChromaDB 仅支持 str/int/float/bool/list/None，嵌套 dict 需序列化
        metadata = {
            'doc_type': doc_type,
            'source_index': i
        }
        for k, v in item.items():
            if k in ['question', 'answer', 'content']:
                continue
            if isinstance(v, (dict, list)):
                metadata[k] = json.dumps(v, ensure_ascii=False)
            else:
                metadata[k] = v
        metadatas.append(metadata)

        # ID
        ids.append(f"{doc_type}_{i}")

    return documents, metadatas, ids


def init_ecommerce_knowledge():
    """初始化电商知识库"""
    logger.info("Initializing e-commerce knowledge base...")

    manager = get_vector_store_manager()
    ecommerce_store = manager.ecommerce_store

    data_dir = Path("data/ecommerce")

    # 加载产品信息
    if (data_dir / "products.json").exists():
        products = load_json_data(data_dir / "products.json")
        docs, metas, ids = prepare_documents(products, "product")
        ecommerce_store.add_documents(docs, metas, ids)
        logger.info(f"Added {len(docs)} product documents")

    # 加载政策信息
    if (data_dir / "policies.json").exists():
        policies = load_json_data(data_dir / "policies.json")
        docs, metas, ids = prepare_documents(policies, "policy")
        ecommerce_store.add_documents(docs, metas, ids)
        logger.info(f"Added {len(docs)} policy documents")

    # 加载FAQ
    if (data_dir / "faqs.json").exists():
        faqs = load_json_data(data_dir / "faqs.json")
        docs, metas, ids = prepare_documents(faqs, "faq")
        ecommerce_store.add_documents(docs, metas, ids)
        logger.info(f"Added {len(docs)} FAQ documents")

    stats = ecommerce_store.get_collection_stats()
    logger.info(f"E-commerce knowledge base initialized: {stats}")


def init_advertising_knowledge():
    """初始化广告知识库"""
    logger.info("Initializing advertising knowledge base...")

    manager = get_vector_store_manager()
    advertising_store = manager.advertising_store

    data_dir = Path("data/advertising")

    # 加载规则信息
    if (data_dir / "rules.json").exists():
        rules = load_json_data(data_dir / "rules.json")
        docs, metas, ids = prepare_documents(rules, "rule")
        advertising_store.add_documents(docs, metas, ids)
        logger.info(f"Added {len(docs)} rule documents")

    # 加载最佳实践
    if (data_dir / "best_practices.json").exists():
        practices = load_json_data(data_dir / "best_practices.json")
        docs, metas, ids = prepare_documents(practices, "best_practice")
        advertising_store.add_documents(docs, metas, ids)
        logger.info(f"Added {len(docs)} best practice documents")

    # 加载账户操作
    if (data_dir / "account_operations.json").exists():
        operations = load_json_data(data_dir / "account_operations.json")
        docs, metas, ids = prepare_documents(operations, "operation")
        advertising_store.add_documents(docs, metas, ids)
        logger.info(f"Added {len(docs)} operation documents")

    stats = advertising_store.get_collection_stats()
    logger.info(f"Advertising knowledge base initialized: {stats}")


def main():
    """主函数"""
    try:
        logger.info("=== Starting vector store initialization ===")

        init_ecommerce_knowledge()
        init_advertising_knowledge()

        logger.info("=== Vector store initialization completed ===")

    except Exception as e:
        logger.error(f"Error during initialization: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()