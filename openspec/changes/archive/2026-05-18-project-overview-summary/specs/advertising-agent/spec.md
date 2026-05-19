## ADDED Requirements

### Requirement: Advertising query handling
系统 SHALL 通过 AdvertisingAgent 处理广告投放类查询，支持广告素材规范、账户操作指导、预算设置、定向人群配置、优化建议等场景，并基于广告知识库内容生成回答。

#### Scenario: Ad material specification inquiry
- **WHEN** 用户询问广告素材的尺寸、格式或文案要求
- **THEN** Agent 从广告知识库检索素材规范文档，生成包含具体参数要求的回答

#### Scenario: Budget setup guidance
- **WHEN** 用户询问广告预算如何设置或出价方式
- **THEN** Agent 检索预算设置相关知识，提供可操作的分步建议（如 OCPM/CPC/CPM 选择）

#### Scenario: No relevant knowledge found
- **WHEN** 广告知识库中未检索到相关文档
- **THEN** Agent 返回兜底文本"抱歉，处理您的广告咨询时遇到了问题。请稍后再试。"

### Requirement: Advertising domain prompt
系统 SHALL 为 AdvertisingAgent 应用专属系统提示词（ADVERTISING_SYSTEM_PROMPT），要求准确引用数据和规则，提供可操作建议，使用专业术语且确保易懂，涉及账户操作时提供分步指导。

#### Scenario: Professional terminology in response
- **WHEN** AdvertisingAgent 调用 LLM 生成广告相关回答
- **THEN** 回答使用广告行业专业术语（ROI、CTR、OCPM 等），同时配以易懂解释

### Requirement: Advertising agent error fallback
系统 SHALL 在 AdvertisingAgent 处理异常时返回友好兜底文本并记录错误。

#### Scenario: Agent processing exception
- **WHEN** AdvertisingAgent 在检索或生成阶段抛出异常
- **THEN** 返回兜底回答，AgentState.error 记录异常信息，不暴露技术细节给用户
