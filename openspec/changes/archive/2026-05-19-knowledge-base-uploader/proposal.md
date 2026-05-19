## Why

当前知识库更新需手动编辑 JSON 文件并重新运行 `scripts/init_vectorstore.py` 全量重建，运维门槛高、操作繁琐，无法在线实时更新。业务人员希望直接上传 PDF/DOCX/Excel/Markdown 等格式文件即可增量更新知识库，并在前端直观看到更新结果。

## What Changes

- 新增文件解析模块，支持 PDF、DOCX、Excel、Markdown 四种格式文件的文本提取与分块
- 新增知识库增量更新 API（FastAPI 端点），接收文件上传 → 解析 → 向量化 → 写入 ChromaDB，无需全量重建
- 在 Gradio 前端新增"知识库管理"面板，支持选择领域（电商/广告）、上传文件、查看更新进度与结果
- 新增 ChromaVectorStore 的增量添加与文档删除方法，替代当前仅支持全量初始化的模式

## Capabilities

### New Capabilities

- `file-parser`: 多格式文件解析器，支持 PDF（PyMuPDF）、DOCX（python-docx）、Excel（openpyxl）、Markdown（正则提取）的文本提取与智能分块
- `knowledge-uploader`: 知识库增量上传服务，接收解析后的文档分块，调用 Embedding 模型向量化后写入 ChromaDB，支持去重和进度反馈
- `gradio-knowledge-panel`: Gradio 前端知识库管理面板，含领域选择、多文件上传、更新进度展示、当前文档列表浏览

### Modified Capabilities

- `vectorstore-management`: 新增按文档 ID 批量删除和按元数据查询文档列表的接口，支持增量更新场景下的文档管理
- `gradio-frontend`: 在现有界面右侧增加知识库管理 Tab 页，与对话 Tab 并列展示

## Impact

- **代码**：新增 `src/utils/file_parser.py`（文件解析）、`src/api/routes.py` 新增上传端点、`gradio_app.py` 新增管理面板、`src/vectorstore/chroma_store.py` 新增增量/删除/查询方法
- **依赖**：新增 `PyMuPDF`（PDF 解析）、`python-docx`（DOCX 解析）、`openpyxl`（Excel 解析）、`python-multipart`（FastAPI 文件上传）
- **数据**：ChromaDB 向量库结构不变，新增文档通过 `add_documents` 增量写入
- **配置**：`config/settings.py` 新增 `UPLOAD_DIR`（文件暂存目录）和 `MAX_UPLOAD_SIZE`（文件大小限制）
