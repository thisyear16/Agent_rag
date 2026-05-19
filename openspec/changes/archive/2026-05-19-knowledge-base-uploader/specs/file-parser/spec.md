## ADDED Requirements

### Requirement: PDF file parsing
系统 SHALL 支持从 PDF 文件中提取文本内容，仅提取文本层（不做 OCR），并返回纯文本字符串。

#### Scenario: Valid PDF with text layer
- **WHEN** 用户上传一个含文本层的 PDF 文件
- **THEN** 系统使用 PyMuPDF 提取全部页面文本，页与页之间以换行分隔

#### Scenario: PDF with no text layer
- **WHEN** 用户上传一个纯扫描图片 PDF（无文本层）
- **THEN** 系统返回空文本并提示"该 PDF 无可提取文本"

### Requirement: DOCX file parsing
系统 SHALL 支持从 DOCX 文件中提取段落文本，保留段落间换行。

#### Scenario: Valid DOCX file
- **WHEN** 用户上传一个 .docx 文件
- **THEN** 系统使用 python-docx 提取所有段落文本，段落间以换行分隔

### Requirement: Excel file parsing
系统 SHALL 支持从 Excel 文件中提取每个 Sheet 的表格内容，将每行转为文本行。

#### Scenario: Valid Excel file
- **WHEN** 用户上传一个 .xlsx 文件
- **THEN** 系统使用 openpyxl 逐 Sheet 读取，每行单元格值以制表符连接，行间换行，Sheet 间以空行分隔

#### Scenario: Empty Excel sheet
- **WHEN** Excel 文件中某个 Sheet 为空
- **THEN** 该 Sheet 跳过不生成文本

### Requirement: Markdown file parsing
系统 SHALL 支持从 Markdown 文件中提取纯文本内容，去除 Markdown 语法标记。

#### Scenario: Valid Markdown file
- **WHEN** 用户上传一个 .md 文件
- **THEN** 系统读取文件内容，去除标题标记（#）、加粗标记（**）等语法符号，保留纯文本

### Requirement: Text chunking
系统 SHALL 将提取的纯文本按字符数分块，默认每块 500 字符，块间重叠 100 字符，确保信息不被截断。

#### Scenario: Long text chunking
- **WHEN** 提取的文本长度超过 500 字符
- **THEN** 文本被分为多个块，每块不超过 500 字符，相邻块有 100 字符重叠

#### Scenario: Short text no chunking
- **WHEN** 提取的文本长度不超过 500 字符
- **THEN** 整段文本作为单个块，不分割

### Requirement: Unsupported format rejection
系统 SHALL 拒绝不支持的文件格式，返回明确错误提示。

#### Scenario: Unsupported file format
- **WHEN** 用户上传非 PDF/DOCX/XLSX/MD 格式的文件
- **THEN** 系统返回错误提示"不支持的文件格式"，不进行解析
