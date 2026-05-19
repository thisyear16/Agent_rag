## Context

当前项目为双领域智能客服系统，面向电商售后与广告投放两大业务场景。传统人工客服依赖人力翻阅文档、人工路由，响应慢且质量参差不齐。系统基于 LangGraph + RAG + vLLM 技术栈构建，以私有化部署的 Qwen 大模型为核心推理引擎，以 ChromaDB 作为向量知识库，通过 BGE-M3 + BGE-Reranker 双阶段检索保障答案质量。

**现有约束：**
- 数据安全：必须私有化部署，禁止数据外传（vLLM 本地推理）
- 领域隔离：电商与广告知识库必须物理隔离，防止跨领域检索污染
- 低延迟：用户等待时间需控制在可接受范围内，Reranker 精排数量须有上限
- 可维护性：知识库内容（JSON 文件）须支持独立更新，不影响推理逻辑

## Goals / Non-Goals

**Goals:**
- 实现用户意图的自动识别与双领域路由（准确率优先）
- 基于知识库内容生成准确、专业、领域适配的客服回答
- 支持混合检索（向量召回 + 精排），提升文档相关性
- 提供 Web 界面（Gradio）和 REST API（FastAPI）两种接入方式
- 全链路可观测：请求追踪、指标采集、结构化日志
- 支持 Docker 容器化部署，适配生产环境

**Non-Goals:**
- 不实现多轮对话上下文记忆（当前为单轮问答模式）
- 不支持第三方 LLM API（OpenAI/Claude），仅使用 vLLM 私有推理
- 不实现知识库的在线实时更新（需离线脚本重新初始化）
- 不实现用户身份认证与权限管理
- 不实现业务系统对接（如订单系统、广告后台直连）

## Decisions

### 决策1：采用 LangGraph 状态机而非简单链式调用

**选择**：LangGraph StateGraph（节点 + 条件边）

**理由**：
- 双领域路由天然契合有向图结构，意图识别节点 → 条件边 → 分领域 Agent 节点，逻辑清晰
- 状态（AgentState TypedDict）贯穿全流程，便于追踪中间结果（意图/置信度/检索文档/元数据）
- 相比简单 if-else 链，LangGraph 更易扩展（可追加新领域节点或并行路径）

**备选方案**：LangChain LCEL 管道 → 路由逻辑嵌入链式结构，复杂度高，状态传递不直观

---

### 决策2：混合检索策略（向量召回 + BGE-Reranker 精排）

**选择**：两阶段检索 — ChromaDB 向量粗排（top_k_retrieval）→ BGE-Reranker 精排（top_k_rerank）→ 相似度阈值过滤

**理由**：
- 纯向量检索对语义理解有限，Reranker 能重新评估 query-doc 相关性，显著提升精度
- 两阶段设计平衡召回率与精度：粗排多召回（保覆盖），精排少保留（保质量）
- 阈值过滤避免低质量文档污染上下文

**备选方案**：BM25 关键词检索 → 对中文短文本领域效果不如向量检索；纯向量检索 → 精度不足

---

### 决策3：领域知识库物理隔离（两个独立 ChromaDB Collection）

**选择**：电商与广告各自维护独立的 ChromaDB Collection，通过 `domain` 参数路由访问

**理由**：
- 防止跨领域检索干扰（如广告术语影响电商问答）
- 支持独立更新各领域知识库，互不影响
- 便于按领域统计文档数量和维度

**备选方案**：单一 Collection + metadata 过滤 → 可行但隔离性弱，过滤逻辑复杂

---

### 决策4：意图识别降级兜底策略

**选择**：LLM JSON 解析成功 → 使用 LLM 结果；JSON 解析失败 → 关键词匹配降级（广告关键词命中则路由广告，否则默认电商）

**理由**：
- LLM 输出偶发格式异常，硬依赖 JSON 解析会导致系统崩溃
- 关键词降级保障最低可用性，广告领域关键词（ROI、CTR、素材、投放）辨识度高
- 默认路由电商（更高频场景）降低误判影响

---

### 决策5：vLLM 私有化部署而非云 API

**选择**：本地 vLLM 推理引擎 + Qwen 模型

**理由**：
- 企业数据安全合规要求，客服对话内容不可外传
- vLLM 支持高并发推理（PagedAttention），性能优于原生 Transformers 推理
- 独立部署便于模型版本控制和硬件资源隔离

## Risks / Trade-offs

- **[风险] 意图识别错误路由** → 缓解：双重机制（LLM + 关键词兜底）+ 置信度日志，便于后续统计和调优
- **[风险] Reranker 延迟增加响应时间** → 缓解：限制精排候选数量（top_k_rerank 配置化），可按场景调整
- **[风险] ChromaDB 本地存储无分布式支持** → 缓解：当前单机部署可接受，规模扩大后可迁移至 Milvus/Weaviate
- **[风险] 知识库内容覆盖不足导致"知识库无相关内容"兜底回答** → 缓解：提示词引导用户联系人工客服，保留可用性
- **[风险] vLLM 推理服务单点故障** → 缓解：Docker 健康检查 + 重启策略，生产可配置副本
- **[Trade-off] 单轮问答 vs 多轮对话** → 当前 messages 字段已在 AgentState 中预留，但未启用上下文注入；实现简单，后续可扩展

## Migration Plan

1. 初始化向量库：运行 `scripts/init_vectorstore.py`，将 `data/` 下 JSON 文档嵌入并写入 ChromaDB
2. 部署 vLLM 服务：执行 `scripts/deploy_vllm.sh`，启动 Qwen 推理引擎
3. 配置环境变量：复制 `.env.dev.example` → `.env`，填写 vLLM 地址、LangSmith Key 等
4. 启动服务：`docker-compose up` 或 `bash start.sh`
5. 验证：访问 Gradio（`http://localhost:7860`）或 FastAPI 文档（`http://localhost:8000/docs`）测试端到端流程

**回滚**：停止 Docker 容器即可，无数据库 migration，ChromaDB 数据保留在 `data/chroma_db/`

## Open Questions

- 是否需要接入多轮对话记忆（对话历史注入 LLM Prompt）？当前 AgentState.messages 已预留但未使用
- 知识库更新频率如何？是否需要增量更新接口而非全量重建
- 广告领域是否需要对接实时数据 API（如广告平台报表），而非仅依赖静态知识库
- Reranker 阈值（SIMILARITY_THRESHOLD）的最优值需通过实际业务数据标定
