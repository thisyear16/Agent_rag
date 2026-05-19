## 1. 环境与依赖准备

- [ ] 1.1 复制 `.env.dev.example` 为 `.env`，填写 vLLM 服务地址、LangSmith API Key 等环境变量
- [ ] 1.2 安装 Python 依赖：`pip install -r requirements.txt`
- [ ] 1.3 验证 ChromaDB 持久化目录 `data/chroma_db/` 已存在且有写权限

## 2. 向量知识库初始化

- [ ] 2.1 运行 `scripts/init_vectorstore.py`，将 `data/ecommerce/` 下 JSON 文件（products.json / policies.json / faqs.json）嵌入并写入 ecommerce Collection
- [ ] 2.2 运行 `scripts/init_vectorstore.py`，将 `data/advertising/` 下 JSON 文件（rules.json / best_practices.json / account_operations.json）嵌入并写入 advertising Collection
- [ ] 2.3 验证两个 Collection 文档数量正确，向量维度与 BGE-M3 输出一致

## 3. vLLM 推理服务部署

- [ ] 3.1 执行 `scripts/deploy_vllm.sh`，启动 vLLM 服务，加载 Qwen 模型
- [ ] 3.2 验证 vLLM 服务健康状态，测试基础推理接口可达

## 4. LangGraph 工作流验证

- [ ] 4.1 验证 `intent_recognition` 节点：输入电商类问题，确认 intent=ecommerce，置信度合理
- [ ] 4.2 验证 `intent_recognition` 节点：输入广告类问题，确认 intent=advertising，置信度合理
- [ ] 4.3 验证 JSON 解析失败的降级策略：模拟 LLM 返回非 JSON 内容，确认关键词兜底路由正确
- [ ] 4.4 验证条件路由：ecommerce 意图路由至 EcommerceAgent，advertising 路由至 AdvertisingAgent

## 5. 混合检索验证

- [ ] 5.1 验证向量召回：输入电商查询，确认从 ecommerce Collection 召回 top_k_retrieval 个候选
- [ ] 5.2 验证 Reranker 精排：确认召回结果经 BGE-Reranker 重新排序后 rerank_score 字段正确
- [ ] 5.3 验证相似度阈值过滤：调低 SIMILARITY_THRESHOLD 后确认低分文档被过滤
- [ ] 5.4 验证领域隔离：电商查询不返回广告领域文档，广告查询不返回电商领域文档

## 6. Agent 端到端验证

- [ ] 6.1 测试 EcommerceAgent：提交"退货政策"类问题，确认回答基于知识库内容且包含具体政策
- [ ] 6.2 测试 EcommerceAgent：提交超出知识库范围的问题，确认引导联系人工客服
- [ ] 6.3 测试 AdvertisingAgent：提交"广告素材规范"类问题，确认回答包含具体格式要求
- [ ] 6.4 测试 AdvertisingAgent：提交"预算设置"类问题，确认回答包含 OCPM/CPC/CPM 说明

## 7. FastAPI 后端验证

- [ ] 7.1 启动 FastAPI 服务，访问 `/docs` 确认 Swagger UI 正常展示
- [ ] 7.2 通过 Swagger 或 curl 调用 `/api/v1` 客服接口，验证返回结构（response/agent_type/intent/confidence）
- [ ] 7.3 验证 `/metrics` 端点返回 Prometheus 格式指标数据
- [ ] 7.4 验证 CORS 配置：跨域请求正常响应

## 8. Gradio 前端验证

- [ ] 8.1 启动 `gradio_app.py`，访问 `http://localhost:7860` 确认界面正常加载
- [ ] 8.2 测试对话功能：输入问题并提交，确认聊天历史正确追加
- [ ] 8.3 验证右侧元数据面板：确认 Agent 类型、意图、置信度在查询后正确更新
- [ ] 8.4 验证检索文档预览：确认最多展示3篇文档的内容摘要
- [ ] 8.5 验证知识库统计面板：点击"刷新统计"确认展示两个 Collection 的文档数量和维度
- [ ] 8.6 验证示例问题：点击示例问题确认文本自动填充至输入框
- [ ] 8.7 验证"清空对话"功能：确认聊天历史和元数据区域被清空

## 9. 可观测性验证

- [ ] 9.1 配置 LangSmith（LANGCHAIN_TRACING_V2=true），执行查询后在 LangSmith 后台确认追踪记录生成
- [ ] 9.2 检查 `logs/intelligent-customer-service.log`，确认关键事件（意图识别、路由决策、检索数量）已记录
- [ ] 9.3 验证 AgentState.metadata 在响应中包含 intent_recognition 和 agent_processing 两个字段

## 10. 容器化部署验证

- [ ] 10.1 执行 `docker-compose up`，确认所有服务容器正常启动
- [ ] 10.2 验证容器化环境下 Gradio 和 FastAPI 服务均可访问
- [ ] 10.3 验证容器重启后 ChromaDB 持久化数据（`data/chroma_db/`）保留完整
