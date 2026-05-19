## ADDED Requirements

### Requirement: StateGraph workflow definition
系统 SHALL 使用 LangGraph StateGraph 定义客服工作流，包含 intent_recognition、ecommerce_agent、advertising_agent 三个节点，及从意图识别到领域 Agent 的条件路由边，以及各 Agent 到 END 的终止边。

#### Scenario: Ecommerce routing
- **WHEN** 意图识别结果为 ecommerce
- **THEN** 工作流将状态路由至 ecommerce_agent 节点处理

#### Scenario: Advertising routing
- **WHEN** 意图识别结果为 advertising
- **THEN** 工作流将状态路由至 advertising_agent 节点处理

#### Scenario: Workflow termination
- **WHEN** 任意领域 Agent 节点执行完成
- **THEN** 工作流流转至 END，返回最终 AgentState

### Requirement: AgentState schema
系统 SHALL 通过 TypedDict 定义 AgentState，包含字段：query（用户查询）、session_id（会话ID）、intent（意图）、intent_confidence（置信度）、intent_reasoning（理由）、retrieved_docs（检索文档）、context（上下文）、messages（消息历史）、response（最终回答）、agent_type（Agent类型）、metadata（元数据）、error（错误信息）。

#### Scenario: State initialization
- **WHEN** 工作流以新查询启动
- **THEN** AgentState 中所有可选字段初始化为 None 或空值，query 和 session_id 为必填项

### Requirement: Workflow singleton
系统 SHALL 以单例模式管理 CustomerServiceWorkflow 实例，避免重复初始化 LLM 和 Agent 资源。

#### Scenario: Singleton reuse
- **WHEN** 多次调用 get_workflow()
- **THEN** 返回同一个 CustomerServiceWorkflow 实例
