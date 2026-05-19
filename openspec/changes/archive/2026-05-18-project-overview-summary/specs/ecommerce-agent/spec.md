## ADDED Requirements

### Requirement: Ecommerce query handling
系统 SHALL 通过 EcommerceAgent 处理电商售后类查询，支持商品咨询、退换货政策、订单问题、物流追踪等场景，并基于电商知识库内容生成回答。

#### Scenario: Product inquiry
- **WHEN** 用户询问商品规格、价格或描述
- **THEN** Agent 从电商知识库检索相关商品信息，结合 ECOMMERCE_SYSTEM_PROMPT 生成准确回答

#### Scenario: Return and refund inquiry
- **WHEN** 用户询问退换货政策
- **THEN** Agent 从电商知识库检索退换货政策文档，生成包含具体规则的回答

#### Scenario: No relevant knowledge found
- **WHEN** 电商知识库中未检索到相关文档
- **THEN** Agent 诚实告知无相关信息，并引导用户联系人工客服

### Requirement: Ecommerce domain prompt
系统 SHALL 为 EcommerceAgent 应用专属系统提示词（ECOMMERCE_SYSTEM_PROMPT），要求回答准确、专业、友好，保持同理心，涉及具体订单时引导用户提供订单号。

#### Scenario: Prompt applied in generation
- **WHEN** EcommerceAgent 调用 LLM 生成回答
- **THEN** 请求中包含 ECOMMERCE_SYSTEM_PROMPT，且 context 和 query 已填充至提示词模板

### Requirement: Agent error fallback
系统 SHALL 在 Agent 处理过程中发生异常时，返回友好兜底文本"抱歉，处理您的请求时遇到了问题。请稍后再试或联系人工客服。"并记录错误日志。

#### Scenario: Agent processing exception
- **WHEN** EcommerceAgent 在检索或生成阶段抛出异常
- **THEN** 返回兜底回答，AgentState.error 记录异常信息，不向用户暴露技术细节
