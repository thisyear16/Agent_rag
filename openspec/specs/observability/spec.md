## ADDED Requirements

### Requirement: LangSmith request tracing
系统 SHALL 支持 LangSmith 全链路追踪，当 LANGCHAIN_TRACING_V2=true 时，自动记录每次工作流调用的完整执行链路（意图识别 → 路由 → 检索 → 生成）。

#### Scenario: Tracing enabled
- **WHEN** 环境变量 LANGCHAIN_TRACING_V2 设为 true 且 LANGCHAIN_API_KEY 已配置
- **THEN** 每次工作流调用在 LangSmith 后台生成完整追踪记录，包含各节点输入/输出

#### Scenario: Tracing disabled
- **WHEN** LANGCHAIN_TRACING_V2 未启用
- **THEN** 系统正常运行，不向 LangSmith 发送任何数据

### Requirement: Structured logging
系统 SHALL 使用结构化日志记录关键事件，包括：工作流启动/完成、意图识别结果、检索文档数量、Agent 处理状态、异常信息。日志写入文件（logs/intelligent-customer-service.log）。

#### Scenario: Request lifecycle logging
- **WHEN** 一次完整的客服查询被处理
- **THEN** 日志中包含 session_id、意图识别结果、路由决策、检索文档数、最终响应状态等关键字段

#### Scenario: Error logging
- **WHEN** 任意节点发生异常
- **THEN** 日志以 ERROR 级别记录异常信息，不影响服务可用性

### Requirement: Request metadata tracking
系统 SHALL 在 AgentState.metadata 中记录各阶段处理元数据，包括 intent_recognition（意图/置信度/理由）和 agent_processing（agent类型/检索文档数），供调试和效果分析使用。

#### Scenario: Metadata accumulation
- **WHEN** 工作流各节点依次执行
- **THEN** metadata 字典在每个节点执行后追加对应的处理信息，最终随响应一起返回
