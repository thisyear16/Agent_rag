## Why

企业在电商售后与广告投放两大业务场景中，长期依赖人工客服处理高频重复问题，存在响应慢、专业门槛高、成本高、无法 7×24 在线等痛点。构建双领域智能客服系统，以 AI 工作流替代人工处理流程，实现即时、专业、一致的自动化客服响应。

## What Changes

- 引入基于 LangGraph 的状态机工作流，实现意图识别 → 路由分发 → RAG 检索 → 答案生成的全链路自动化
- 构建电商售后（ecommerce）与广告投放（advertising）两个独立领域的知识库（ChromaDB 向量存储）
- 集成 BGE-M3 向量召回 + BGE-Reranker 精排的混合检索策略，提升文档相关性
- 接入 vLLM 推理引擎部署 Qwen 大模型，实现私有化、低延迟推理
- 提供 FastAPI REST 接口和 Gradio Web 界面两种接入方式
- 集成 LangSmith 全链路追踪 + Prometheus 指标 + 日志监控体系

## Capabilities

### New Capabilities

- `intent-recognition`: 基于 LLM 的用户意图识别，将查询分类为电商或广告领域，含置信度评分与降级关键词匹配兜底
- `langgraph-workflow`: LangGraph 状态机工作流，定义意图识别节点、条件路由边、两个领域 Agent 节点及 END 终态
- `hybrid-retrieval`: 混合检索器，向量召回（粗排）+ BGE-Reranker 精排 + 相似度阈值过滤，支持按领域隔离检索
- `ecommerce-agent`: 电商售后 Agent，支持商品咨询、退换货、订单、物流等场景，专属系统提示词驱动生成
- `advertising-agent`: 广告投放 Agent，支持素材规范、账户操作、预算设置、定向人群等场景，专属系统提示词驱动生成
- `vectorstore-management`: ChromaDB 向量库管理，含电商与广告两个独立 Collection，支持文档写入与统计
- `gradio-frontend`: Gradio Web 界面，含聊天历史、元数据展示（意图/置信度/Agent类型）、检索文档预览、知识库统计
- `fastapi-backend`: FastAPI REST 后端，提供 `/api/v1` 接口，集成 Prometheus 指标端点与 Swagger 文档
- `observability`: 全链路可观测体系，LangSmith 追踪 + Prometheus 指标 + 结构化日志

### Modified Capabilities

（无现有 spec 需变更）

## Impact

- **代码**：`src/graph/`（工作流/节点/状态）、`src/agents/`（三层 Agent 体系）、`src/vectorstore/`（向量存储/混合检索）、`src/models/`（LLM 客户端/Embedding/Reranker）、`src/api/`（FastAPI 路由）、`src/utils/`（日志/监控）
- **配置**：`config/settings.py`（环境变量统一管理）、`config/prompts.py`（意图识别/领域系统提示词）
- **数据**：`data/ecommerce/`（商品、政策、FAQ JSON）、`data/advertising/`（规则、最佳实践、账户操作 JSON）、`data/chroma_db/`（持久化向量索引）
- **依赖**：langgraph、langchain、chromadb、fastapi、gradio、vllm、sentence-transformers（BGE-M3/Reranker）、prometheus-client、langsmith
- **部署**：Docker / docker-compose 容器化，支持 vLLM 独立部署（`scripts/deploy_vllm.sh`）
