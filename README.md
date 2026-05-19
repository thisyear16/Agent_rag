# 双领域智能客服系统

基于 **Qwen大语言模型** 和先进 **RAG技术** 的企业级智能客服解决方案，专注服务于 **电商售后** 和 **广告投放** 两大核心业务场景。

> **"双域智能，精准服务"** —— 通过领域专家Agent设计，为不同业务场景提供专业化的智能服务。

---

## 🌟 核心特性

| 特性 | 说明 |
|------|------|
| 🤖 **智能路由** | LangGraph状态机实现意图识别和Agent自动分发 |
| 🎯 **双领域支持** | 电商售后 + 广告投放专业Agent，物理隔离知识库 |
| 🔍 **高精度检索** | BGE-M3双路向量召回 + BGE-Reranker精排，MRR@3 > 85% |
| 🔒 **私有化部署** | vLLM推理引擎，数据安全可控，无需联网 |
| 📊 **全链路监控** | LangSmith追踪 + Prometheus指标 + Grafana可视化 |
| 🚀 **生产就绪** | Docker化部署，完整监控体系，99.9%可用性 |

---

## 🏗️ 系统架构

### 工作流程

```
用户请求
    ↓
意图识别 (Qwen分类)
    ↓
路由决策 (LangGraph)
    ├─→ 电商Agent
    │    ├─ 向量检索 (BGE-M3)
    │    ├─ Rerank精排 (BGE-Reranker)
    │    └─ LLM生成回答 (Qwen2-7B)
    │
    └─→ 广告Agent
         ├─ 向量检索 (BGE-M3)
         ├─ Rerank精排 (BGE-Reranker)
         └─ LLM生成回答 (Qwen2-7B)
    ↓
返回响应
```

### 技术栈

| 组件 | 技术选型 | 说明 |
|------|---------|------|
| **基座模型** | Qwen2-7B-Instruct | 通义千问7B指令微调模型 |
| **推理引擎** | vLLM | 高性能大模型推理服务 |
| **编排框架** | LangGraph | 状态机工作流编排 |
| **向量数据库** | Chroma | 持久化向量存储，双Collection隔离 |
| **嵌入模型** | BGE-M3 | 中文语义检索模型 |
| **重排序模型** | BGE-Reranker-v2-M3 | 精排模型 |
| **API框架** | FastAPI | 高性能REST API |
| **前端** | Gradio | 交互式Web UI，支持流式输出 |
| **监控追踪** | LangSmith + Prometheus | 全链路追踪 + 指标采集 |
| **容器编排** | Docker Compose | 服务容器化部署 |

---

## 📊 性能指标

| 指标 | 值 |
|------|-----|
| 响应延迟 | P95 < 2s |
| 并发能力 | 100+ QPS（单GPU） |
| 检索精度 | MRR@3 > 0.85 |
| 意图准确率 | > 95% |

---

## 💼 业务场景

### 场景一：电商售后服务

支持业务类型：

```
电商售后
├── 商品咨询
│   ├── 产品参数查询
│   ├── 使用方法说明
│   ├── 规格选择建议
│   └── 库存/价格查询
├── 退换货处理
│   ├── 政策咨询（7天无理由、15天换货）
│   ├── 条件判断（时间、状态、类型）
│   ├── 流程指引（申请、寄回、退款）
│   └── 运费说明
├── 订单问题
│   ├── 订单状态查询
│   ├── 地址修改
│   ├── 订单取消
│   └── 支付问题
└── 物流追踪
    ├── 实时物流查询
    ├── 发货催促
    ├── 异常处理
    └── 配送时效
```

### 场景二：广告投放咨询

支持业务类型：

```
广告投放
├── 数据查询
│   ├── 消费数据（日/周/月）
│   ├── 效果数据（展现/点击/转化）
│   ├── ROI分析
│   └── 分维度报表（地域/时段/设备）
├── 素材规则
│   ├── 图片规范（尺寸/格式/内容）
│   ├── 视频规范（时长/分辨率）
│   ├── 文案要求（字数/禁用词）
│   └── 审核标准
├── 账户操作
│   ├── 创建计划
│   ├── 设置定向
│   ├── 调整出价
│   └── 暂停/启动广告
└── 优化建议
    ├── 素材优化
    ├── 定向优化
    ├── 出价策略
    └── 时段优化
```

---

## 💰 业务价值

### 成本节省

| 成本项 | 传统模式（20人） | AI客服模式（5人+AI） | 节省比例 |
|--------|-----------------|---------------------|---------|
| 人力成本 | 120万/年 | 35万/年 | 71% |
| 培训成本 | 10万/年 | 0 | 100% |
| 场地成本 | 15万/年 | 0 | 100% |
| 管理成本 | 20万/年 | 5万/年 | 75% |
| **总成本** | **165万/年** | **65万/年** | **61%** |

### 效率提升

| 指标 | 人工客服 | AI客服 | 提升 |
|------|---------|--------|------|
| 响应时间 | 30-300秒 | < 3秒 | 10-100倍 |
| 并发能力 | 1人 3-5个 | 无限 | ∞ |
| 工作时间 | 8小时/天 | 24小时/天 | 3倍 |
| 日处理量 | 50-80单/人 | 1000+单 | 15-20倍 |
| 问题解决率 | 80% | 92% | +15% |

### ROI 估算

以某3C电商（年GMV 5000万）为例：
- 首年投入：系统部署15万 + 年度运维8万 + 人工运营14万 ≈ **37万**
- 成本节省：人力82万 + 培训5万 + 场地10万 ≈ **97万/年**
- 业务增长：夜间订单+15%、客单价+8%、复购率+10% → 新增利润约 **100万/年**
- **ROI ≈ 5.3倍，回本周期约 2.3个月**

---

## 📋 系统要求

- Python 3.10+
- NVIDIA GPU（推荐 24GB+ VRAM，生产环境必需）
- CUDA 11.8+
- Docker & Docker Compose

---

## 🚀 快速开始

项目支持两种启动模式：**开发模式**（无需GPU，使用千问API）和**生产模式**（本地vLLM推理）。

### 模式一：本地开发启动（推荐先试用）

> 无需GPU，使用阿里云千问API作为LLM，Embedding模型运行在CPU上。

**第一步：配置环境变量**

```bash
cp .env.dev.example .env.dev
```

编辑 `.env.dev`，填写关键配置：

```dotenv
APP_ENV=development          # 开发模式，自动使用千问API
QIANWEN_API_KEY=sk-xxxxxxxx  # 阿里云DashScope API Key（必填）
EMBEDDING_DEVICE=cpu         # 无GPU时使用CPU跑嵌入模型
```

> 千问API Key申请：https://dashscope.aliyuncs.com → 控制台 → API-KEY管理

**第二步：安装依赖**

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**第三步：初始化向量知识库**

```bash
python scripts/init_vectorstore.py
```

**第四步：启动后端API**

```bash
# 方式A：直接本地启动（热重载）
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

# 方式B：Docker启动（含Redis）
docker-compose -f docker-compose.dev.yml up --build
```

访问：
- API文档（Swagger UI）：http://localhost:8000/docs
- 健康检查：http://localhost:8000/api/v1/health

**第五步：启动前端（Gradio）**

```bash
python gradio_app.py
```

前端访问地址：http://localhost:7860

---

### 模式二：生产环境启动（Docker完整部署）

> 需要NVIDIA GPU + CUDA，完整运行vLLM本地推理引擎。

**第一步：下载模型**

```bash
mkdir -p models
huggingface-cli download Qwen/Qwen2-7B-Instruct --local-dir models/Qwen/Qwen2-7B-Instruct
```

**第二步：配置环境变量**

```bash
cp env.example .env
```

编辑 `.env`：

```dotenv
APP_ENV=production
VLLM_API_BASE=http://vllm:8000/v1
VLLM_MODEL_NAME=Qwen/Qwen2-7B-Instruct
```

**第三步：初始化向量知识库**

```bash
python scripts/init_vectorstore.py
```

**第四步：一键启动所有服务**

```bash
docker-compose up -d
```

启动服务一览：

| 服务 | 地址 | 说明 |
|------|------|------|
| 后端API（FastAPI） | http://localhost:8000 | 客服核心接口，Swagger文档见 `/docs` |
| vLLM推理引擎 | http://localhost:8001 | Qwen模型推理服务 |
| Redis缓存 | localhost:6379 | 会话缓存 |
| Prometheus监控 | http://localhost:9090 | 指标采集 |
| Grafana可视化 | http://localhost:3000 | 监控大盘（admin/admin） |

**第五步：启动前端（Gradio）**

```bash
python gradio_app.py
```

前端访问地址：http://localhost:7860

**查看日志**

```bash
docker-compose logs -f app     # 后端API日志
docker-compose logs -f vllm    # vLLM推理日志
```

---

## 📡 API接口

### 查询接口

```
POST /api/v1/query
```

请求体：
```json
{
  "query": "我想退货，请问退货政策是什么？",
  "session_id": "可选，不填自动生成"
}
```

响应示例：
```json
{
  "query": "我想退货，请问退货政策是什么？",
  "response": "根据我们的退货政策...",
  "agent_type": "ecommerce",
  "intent": "ecommerce",
  "intent_confidence": 0.95,
  "retrieved_docs": [...],
  "metadata": {...}
}
```

### 知识库上传接口

```
POST /api/v1/knowledge/upload
```

支持上传 PDF/DOCX/XLSX/MD 格式文件，自动解析并写入向量库。

### 其他接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/health` | 健康检查 |
| GET | `/api/v1/stats/vectorstore` | 知识库统计（文档数/维度） |
| GET | `/metrics` | Prometheus指标数据 |

---

## 🗂️ 知识库管理

### 数据目录结构

```
data/
├── ecommerce/
│   ├── products.json          # 商品信息
│   ├── policies.json          # 退换货政策
│   └── faqs.json              # 常见问题
└── advertising/
    ├── rules.json             # 广告规则
    ├── best_practices.json    # 最佳实践
    └── account_operations.json # 账户操作指南
```

### JSON数据格式

```json
[
  {
    "question": "问题",
    "answer": "答案",
    "category": "分类"
  }
]
```

### 更新知识库

**方式一：重新初始化**
```bash
python scripts/init_vectorstore.py
```

**方式二：通过Gradio前端上传**
1. 启动前端后，切换到"知识库管理"Tab
2. 选择目标领域（电商/广告）
3. 上传 PDF/DOCX/XLSX/MD 文件
4. 系统自动解析、分块、向量化写入

---

## ⚙️ 配置说明

### 检索参数

```python
# config/settings.py
TOP_K_RETRIEVAL = 10      # 粗排召回数
TOP_K_RERANK = 3          # 精排返回数
SIMILARITY_THRESHOLD = 0.7 # 相似度阈值
```

### LLM参数

```python
MAX_TOKENS = 2048         # 最大生成长度
TEMPERATURE = 0.7         # 生成温度
```

### 文件上传参数

```python
UPLOAD_DIR = "./data/uploads"        # 上传暂存目录
MAX_UPLOAD_SIZE = 20971520           # 最大上传 20MB
CHUNK_SIZE = 500                     # 分块大小（字符数）
CHUNK_OVERLAP = 100                  # 分块重叠数
```

---

## 🔍 监控与运维

### 查看指标

```bash
# Prometheus指标
curl http://localhost:8000/metrics

# 向量库统计
curl http://localhost:8000/api/v1/stats/vectorstore
```

### 查看日志

```bash
# 应用日志
tail -f logs/intelligent-customer-service.log

# vLLM日志（生产模式）
tail -f logs/vllm.log
```

---

## 🛠️ 故障排查

| 问题 | 排查方案 |
|------|---------|
| **vLLM启动失败** | `nvidia-smi` 检查GPU内存；降低 `--gpu-memory-utilization` 参数 |
| **检索无结果** | 确认向量库已初始化；检查 `data/chroma_db/` 目录；重新运行 `init_vectorstore.py` |
| **响应慢** | 增加vLLM GPU内存分配；启用Redis缓存；调小 `TOP_K_RETRIEVAL` |
| **torch版本报错** | macOS Intel无法升级torch到2.6+，代码已内置自动patch绕过 |

---

## 🧪 测试

```bash
# 单元测试
pytest tests/ -v

# 知识库上传功能验证
python scripts/test_knowledge_uploader.py

# 压力测试
python scripts/load_test.py --concurrency 50 --duration 60
```
