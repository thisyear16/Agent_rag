## ADDED Requirements

### Requirement: Two-stage hybrid retrieval
系统 SHALL 实现两阶段混合检索：第一阶段向量粗排（ChromaDB），第二阶段 BGE-Reranker 精排，最终按 rerank_score 降序返回 top_k_rerank 个文档。

#### Scenario: Normal retrieval flow
- **WHEN** 用户查询命中向量库中的文档
- **THEN** 系统先通过 ChromaDB 召回 top_k_retrieval 个候选，再经 BGE-Reranker 精排后返回 top_k_rerank 个结果，每个结果含 content、metadata、vector_distance、rerank_score、source 字段

#### Scenario: No documents found
- **WHEN** ChromaDB 向量召回结果为空
- **THEN** 系统返回空列表，Agent 使用默认兜底文本"暂无相关知识库内容"

### Requirement: Similarity threshold filtering
系统 SHALL 在精排后对结果按相似度阈值（SIMILARITY_THRESHOLD）过滤，低于阈值的文档不进入上下文构建。

#### Scenario: Threshold filtering applied
- **WHEN** 精排完成后部分文档 rerank_score 低于 SIMILARITY_THRESHOLD
- **THEN** 这些低分文档被过滤，仅高分文档传入 Agent 生成阶段

#### Scenario: All documents filtered
- **WHEN** 所有精排文档均低于阈值
- **THEN** 返回空列表，Agent 使用兜底文本

### Requirement: Domain-isolated retrieval
系统 SHALL 按领域（ecommerce/advertising）隔离检索，每个 HybridRetriever 实例仅访问对应领域的 ChromaDB Collection，不跨领域混合召回。

#### Scenario: Domain isolation
- **WHEN** EcommerceAgent 执行检索
- **THEN** 仅从 ecommerce Collection 召回文档，不包含 advertising 领域文档
