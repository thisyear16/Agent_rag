## ADDED Requirements

### Requirement: LLM-based intent classification
系统 SHALL 使用 LLM 对用户输入进行意图分类，将查询归属于 `ecommerce`（电商售后）或 `advertising`（广告投放）领域，并返回置信度（0.0-1.0）和判断理由。

#### Scenario: Successful intent recognition
- **WHEN** 用户提交查询且 LLM 返回合法 JSON（含 intent/confidence/reasoning 字段）
- **THEN** 系统解析 JSON，将 intent、confidence、reasoning 写入 AgentState，并路由至对应领域 Agent

#### Scenario: LLM returns invalid JSON
- **WHEN** LLM 返回内容无法解析为合法 JSON
- **THEN** 系统启动降级策略：检查查询中是否含广告关键词（广告/投放/素材/账户/ROI/CTR），命中则分类为 advertising，否则默认 ecommerce，置信度设为 0.6

#### Scenario: Low confidence routing
- **WHEN** 意图识别成功但置信度低于 0.5
- **THEN** 系统记录警告日志，仍按识别结果路由，不阻断流程

### Requirement: Intent metadata persistence
系统 SHALL 将意图识别结果（intent/confidence/reasoning）写入 AgentState 的 metadata 字段，供后续可观测性追踪使用。

#### Scenario: Metadata written after recognition
- **WHEN** 意图识别节点执行完成（无论成功或降级）
- **THEN** state.metadata['intent_recognition'] 包含 intent、confidence、reasoning 三个字段
