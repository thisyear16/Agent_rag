## ADDED Requirements

### Requirement: Dual domain vector collections
系统 SHALL 在 ChromaDB 中维护两个独立的 Collection（ecommerce 和 advertising），各自存储对应领域的知识文档向量，互不干扰。

#### Scenario: Collection isolation
- **WHEN** 系统初始化向量库
- **THEN** ecommerce Collection 和 advertising Collection 各自独立创建，文档和向量索引不共享

### Requirement: Document ingestion from JSON
系统 SHALL 支持从 JSON 文件批量导入知识文档到对应 Collection，包含文档文本内容和元数据。

#### Scenario: Batch document import
- **WHEN** 运行 scripts/init_vectorstore.py
- **THEN** data/ecommerce/ 下的 JSON 文件导入 ecommerce Collection，data/advertising/ 下的 JSON 文件导入 advertising Collection

### Requirement: Collection statistics query
系统 SHALL 提供查询各 Collection 文档数量和向量维度的接口，供 Gradio 界面展示知识库状态。

#### Scenario: Stats retrieval
- **WHEN** 调用 get_collection_stats()
- **THEN** 返回包含 count（文档数量）和 dimension（向量维度）的字典

### Requirement: Vector store singleton
系统 SHALL 以单例模式管理 VectorStoreManager，避免重复初始化 ChromaDB 连接。

#### Scenario: Singleton reuse
- **WHEN** 多次调用 get_vector_store_manager()
- **THEN** 返回同一个 VectorStoreManager 实例
