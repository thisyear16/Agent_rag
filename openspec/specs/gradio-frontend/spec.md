## ADDED Requirements

### Requirement: Chat interface with history
系统 SHALL 提供基于 Gradio Chatbot 组件的对话界面，展示完整对话历史，支持文本输入和点击发送/回车提交。

#### Scenario: User submits query
- **WHEN** 用户在输入框输入问题并点击"发送"或按回车
- **THEN** 问题和系统回答追加至对话历史，输入框清空

#### Scenario: Chat history display
- **WHEN** 完成多轮问答
- **THEN** Chatbot 组件显示所有历史 [用户问题, 系统回答] 对

### Requirement: Agent metadata display
系统 SHALL 在界面右侧展示处理元数据，包括 Agent 类型（ecommerce/advertising）、识别的意图、置信度百分比。

#### Scenario: Metadata shown after query
- **WHEN** 工作流处理完成并返回结果
- **THEN** 右侧面板更新显示 Agent 类型、意图、置信度（格式为 xx.xx%）

### Requirement: Retrieved documents preview
系统 SHALL 展示本次检索到的前3篇文档的内容摘要（截取前200字符），帮助用户了解回答依据。

#### Scenario: Documents displayed
- **WHEN** 检索到相关文档
- **THEN** 右侧检索文档区域展示最多3篇文档的内容预览

#### Scenario: No documents retrieved
- **WHEN** 检索结果为空
- **THEN** 显示"未检索到相关文档"

### Requirement: Knowledge base statistics panel
系统 SHALL 展示电商和广告两个知识库的文档数量和向量维度，并提供"刷新统计"按钮。

#### Scenario: Stats refresh
- **WHEN** 用户点击"刷新统计"
- **THEN** 界面更新显示最新的知识库文档数量和维度信息

### Requirement: Example questions
系统 SHALL 在界面底部提供示例问题列表，点击后自动填充到输入框，降低用户使用门槛。

#### Scenario: Example question click
- **WHEN** 用户点击示例问题
- **THEN** 该问题文本自动填充至输入框
