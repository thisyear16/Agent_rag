## ADDED Requirements

### Requirement: File upload and parsing pipeline
系统 SHALL 接收上传的文件，校验格式和大小，解析为文本分块，向量化后增量写入指定领域的 ChromaDB Collection。

#### Scenario: Successful upload and ingestion
- **WHEN** 用户上传一个有效文件并选择领域（ecommerce/advertising）
- **THEN** 系统校验文件格式和大小 → 解析提取文本 → 分块 → 向量化 → 写入 ChromaDB，返回成功消息和写入的文档数量

#### Scenario: File size exceeds limit
- **WHEN** 上传文件大小超过 MAX_UPLOAD_SIZE 配置
- **THEN** 系统拒绝上传并返回错误提示"文件大小超过限制"

### Requirement: Document ID generation and deduplication
系统 SHALL 为每个文档分块生成 `{domain}_{filename}_{chunk_index}` 格式的 ID，相同 ID 的文档在 ChromaDB 中自动覆盖（upsert），避免重复。

#### Scenario: Re-upload same file
- **WHEN** 用户重复上传同一文件名到同一领域
- **THEN** 旧文档被新文档覆盖，Collection 中不产生重复条目

### Requirement: Upload progress feedback
系统 SHALL 在 Gradio 前端逐步反馈上传处理进度（解析中 → 分块中 → 向量化中 → 写入完成）。

#### Scenario: Progress display during upload
- **WHEN** 文件正在处理中
- **THEN** Gradio 界面显示当前处理阶段和已完成的文档数

### Requirement: FastAPI upload endpoint
系统 SHALL 通过 FastAPI 提供 `POST /api/v1/knowledge/upload` 端点，接收 multipart 文件上传和领域参数。

#### Scenario: API upload success
- **WHEN** 客户端通过 API 上传文件并指定 domain 参数
- **THEN** 返回 HTTP 200，响应体包含 success=true、写入文档数、文档 ID 列表

#### Scenario: API upload invalid domain
- **WHEN** 客户端指定非 ecommerce/advertising 的 domain
- **THEN** 返回 HTTP 400，错误信息"无效的领域参数"
