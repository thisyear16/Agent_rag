## ADDED Requirements

### Requirement: Document deletion by ID prefix
系统 SHALL 支持按文档 ID 前缀批量删除文档，用于删除同一文件的所有分块。

#### Scenario: Delete all chunks of a file
- **WHEN** 用户按文件名前缀删除文档（如 `ecommerce_退货政策_v2`）
- **THEN** 系统删除所有 ID 以该前缀开头的文档，返回删除数量

### Requirement: Document list query with metadata
系统 SHALL 支持查询 Collection 中所有文档的 ID、内容摘要和元数据，用于前端文档列表展示。

#### Scenario: Query all documents
- **WHEN** 调用文档列表查询接口
- **THEN** 返回所有文档的 ID、内容前 100 字符和 metadata（含 source_file、doc_type 等）
