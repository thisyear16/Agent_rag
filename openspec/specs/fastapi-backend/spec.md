## ADDED Requirements

### Requirement: Customer service REST API
系统 SHALL 通过 FastAPI 提供客服查询 REST API，路由前缀为 `/api/v1`，接受用户查询和 session_id，返回包含 response、agent_type、intent、confidence、retrieved_docs 的 JSON 响应。

#### Scenario: Successful API call
- **WHEN** 客户端向 `/api/v1/chat`（或等效端点）发送含查询文本的 POST 请求
- **THEN** 返回 HTTP 200，响应体包含 response（回答文本）、agent_type、intent、intent_confidence、retrieved_docs 字段

#### Scenario: API error handling
- **WHEN** 工作流执行过程中发生异常
- **THEN** 返回包含 error 字段的 JSON，HTTP 状态码反映错误类型，不暴露系统内部栈信息

### Requirement: CORS middleware
系统 SHALL 配置 CORS 中间件，允许跨域请求，支持前端页面或第三方客户端集成。

#### Scenario: Cross-origin request accepted
- **WHEN** 浏览器发起跨域 API 请求
- **THEN** 响应头包含适当的 Access-Control-Allow-Origin，请求成功处理

### Requirement: Prometheus metrics endpoint
系统 SHALL 挂载 Prometheus 指标端点（/metrics），暴露服务运行指标，供监控系统采集。

#### Scenario: Metrics endpoint accessible
- **WHEN** 监控系统访问 /metrics
- **THEN** 返回 Prometheus 格式的指标数据

### Requirement: API documentation
系统 SHALL 通过 FastAPI 自动生成 Swagger UI 文档，访问 /docs 可查看所有接口定义和调试界面。

#### Scenario: Swagger docs available
- **WHEN** 开发者访问 /docs
- **THEN** 展示所有 API 接口的参数定义、请求/响应 Schema 和可交互调试界面
