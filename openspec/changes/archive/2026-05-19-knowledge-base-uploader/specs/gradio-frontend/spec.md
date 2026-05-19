## MODIFIED Requirements

### Requirement: Knowledge base statistics panel
系统 SHALL 展示电商和广告两个知识库的文档数量和向量维度，并提供"刷新统计"按钮。

#### Scenario: Stats refresh
- **WHEN** 用户点击"刷新统计"
- **THEN** 界面更新显示最新的知识库文档数量和维度信息

#### Scenario: Stats after upload
- **WHEN** 用户通过知识库管理面板上传新文件后
- **THEN** 统计面板自动更新，文档数量增加

## ADDED Requirements

### Requirement: Tab layout for right panel
系统 SHALL 将右侧面板改为 Tabs 布局，包含"对话信息"和"知识库管理"两个 Tab 页，默认显示"对话信息"。

#### Scenario: Default tab display
- **WHEN** 用户首次打开页面
- **THEN** 右侧面板默认展示"对话信息"Tab（元数据、检索文档、统计）
