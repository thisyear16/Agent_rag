## 1. 环境与依赖准备

- [x] 1.1 安装新依赖：`pip install PyMuPDF python-docx openpyxl python-multipart`
- [x] 1.2 在 `config/settings.py` 新增 `UPLOAD_DIR=./data/uploads` 和 `MAX_UPLOAD_SIZE=20971520`（20MB）配置项
- [x] 1.3 创建 `data/uploads/` 目录，并将 `data/uploads/` 加入 `.gitignore`

## 2. 文件解析模块

- [x] 2.1 创建 `src/utils/file_parser.py`，实现 `FileParser` 类
- [x] 2.2 实现 `parse_pdf(file_path)` 方法：使用 PyMuPDF 提取文本，无文本层返回空并提示
- [x] 2.3 实现 `parse_docx(file_path)` 方法：使用 python-docx 提取段落文本
- [x] 2.4 实现 `parse_excel(file_path)` 方法：使用 openpyxl 逐 Sheet 读取，跳过空 Sheet
- [x] 2.5 实现 `parse_markdown(file_path)` 方法：读取文件并去除 Markdown 语法标记
- [x] 2.6 实现 `parse(file_path)` 分派方法：根据文件扩展名调用对应解析器，不支持格式返回错误
- [x] 2.7 实现 `chunk_text(text, chunk_size=500, overlap=100)` 分块方法：按字符数分块，重叠切割
- [x] 2.8 验证：分别用示例 PDF/DOCX/XLSX/MD 文件测试解析和分块结果

## 3. ChromaVectorStore 增量管理

- [x] 3.1 在 `ChromaVectorStore` 新增 `delete_by_id_prefix(prefix)` 方法：按 ID 前缀批量删除文档
- [x] 3.2 在 `ChromaVectorStore` 新增 `list_documents(limit, offset)` 方法：查询文档 ID、内容摘要和元数据
- [x] 3.3 验证：测试增量添加文档、按前缀删除、列表查询功能

## 4. 知识库上传服务

- [x] 4.1 创建 `src/services/knowledge_uploader.py`，实现 `KnowledgeUploader` 类
- [x] 4.2 实现 `upload_files(files, domain)` 方法：校验格式/大小 → 解析 → 分块 → 向量化 → 写入 ChromaDB
- [x] 4.3 实现 ID 生成策略：`{domain}_{filename}_{chunk_index}`
- [x] 4.4 实现 `stream_upload(files, domain)` 流式方法：逐步 yield 进度事件（解析/分块/向量化/写入）
- [x] 4.5 验证：上传示例文件，确认文档增量写入 ChromaDB 且可被检索到

## 5. FastAPI 上传端点

- [x] 5.1 在 `src/api/schemas.py` 新增 `UploadResponse` Schema
- [x] 5.2 在 `src/api/routes.py` 新增 `POST /api/v1/knowledge/upload` 端点
- [x] 5.3 验证：通过 curl/Swagger 测试文件上传接口

## 6. Gradio 知识库管理面板

- [x] 6.1 将右侧面板改为 `gr.Tabs` 布局：Tab1"对话信息"（现有内容）、Tab2"知识库管理"
- [x] 6.2 在"知识库管理"Tab 中添加领域选择下拉框（ecommerce/advertising）
- [x] 6.3 添加文件上传组件（`gr.File`，支持多文件，限制格式）
- [x] 6.4 添加上传进度展示区（`gr.Markdown`，逐步更新阶段和数量）
- [x] 6.5 添加文档列表展示区（`gr.Dataframe`，显示 ID/内容摘要/来源文件名）
- [x] 6.6 实现上传处理函数：调用 `KnowledgeUploader.stream_upload`，逐步更新进度和文档列表
- [x] 6.7 验证：在 Gradio 界面上传文件，确认进度展示和文档列表刷新正常

## 7. 端到端验证

- [x] 7.1 上传 PDF 文件到电商领域，确认文档写入且问答可检索到
- [x] 7.2 上传 DOCX 文件到广告领域，确认文档写入且问答可检索到
- [x] 7.3 上传 Excel 文件到电商领域，确认表格内容正确提取和检索
- [x] 7.4 上传 Markdown 文件到广告领域，确认内容正确提取和检索
- [x] 7.5 重复上传同一文件，确认旧文档被覆盖（去重）
- [x] 7.6 上传超大文件（超过 20MB），确认被拒绝
- [x] 7.7 上传不支持格式文件，确认被拒绝并提示
