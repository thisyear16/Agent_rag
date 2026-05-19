## ADDED Requirements

### Requirement: Knowledge management tab panel
系统 SHALL 在 Gradio 界面右侧使用 Tabs 组件，新增"知识库管理"Tab 页，与"对话信息"Tab 并列展示。

#### Scenario: Tab switching
- **WHEN** 用户点击"知识库管理"Tab
- **THEN** 显示知识库管理面板，包含领域选择、文件上传区、进度展示和文档列表

### Requirement: Domain selector
系统 SHALL 在知识库管理面板中提供领域选择下拉框，选项为"电商售后（ecommerce）"和"广告投放（advertising）"。

#### Scenario: Domain selection
- **WHEN** 用户选择"广告投放"领域
- **THEN** 后续上传的文件将被写入 advertising Collection

### Requirement: File upload component
系统 SHALL 在知识库管理面板中提供文件上传组件，支持多文件上传，限制格式为 .pdf/.docx/.xlsx/.md。

#### Scenario: Upload multiple files
- **WHEN** 用户同时选择多个文件并上传
- **THEN** 文件按顺序逐个解析和入库，进度逐文件更新

#### Scenario: Upload unsupported format
- **WHEN** 用户上传 .txt 或 .csv 等不支持的格式
- **THEN** 界面提示"不支持的文件格式"并跳过该文件

### Requirement: Upload progress display
系统 SHALL 在上传过程中显示处理进度，包括当前文件名、处理阶段（解析/分块/向量化/写入）和完成数量。

#### Scenario: Progress update
- **WHEN** 文件正在向量化
- **THEN** 界面显示"正在向量化：2/5 块"等进度信息

### Requirement: Document list browser
系统 SHALL 在知识库管理面板中展示当前 Collection 的文档列表，包含文档 ID、内容摘要（前 100 字符）、来源文件名。

#### Scenario: View document list
- **WHEN** 用户进入"知识库管理"Tab
- **THEN** 界面自动加载并展示当前选中领域的文档列表

#### Scenario: Refresh document list
- **WHEN** 用户上传新文件后
- **THEN** 文档列表自动刷新，新增文档出现在列表中
