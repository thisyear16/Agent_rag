# 复制环境变量模板
cp .env.example .env

# 编辑.env，填入必要配置
# 重点配置:
# - VLLM_API_BASE
# - LANGCHAIN_API_KEY

# 下载Qwen模型（约14GB）
mkdir -p models
huggingface-cli download Qwen/Qwen2-7B-Instruct --local-dir models/Qwen/Qwen2-7B-Instruct

# 下载BGE嵌入模型会自动缓存到~/.cache/huggingface


# 准备知识库数据（已提供示例数据）
# data/ecommerce/ - 电商知识
# data/advertising/ - 广告知识

# 初始化向量数据库
python scripts/init_vectorstore.py


# 准备知识库数据（已提供示例数据）
# data/ecommerce/ - 电商知识
# data/advertising/ - 广告知识

# 初始化向量数据库
python scripts/init_vectorstore.py


# 构建并启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f app