#!/bin/bash

# vLLM部署脚本

set -e

echo "=== vLLM Deployment Script ==="

# 配置
MODEL_NAME="Qwen/Qwen2-7B-Instruct"
MODEL_PATH="./models/${MODEL_NAME}"
PORT=8001
GPU_MEMORY_UTIL=0.90
MAX_MODEL_LEN=8192

# 检查GPU
if ! command -v nvidia-smi &> /dev/null; then
    echo "Error: NVIDIA GPU not found"
    exit 1
fi

echo "GPU Info:"
nvidia-smi --query-gpu=name,memory.total --format=csv

# 检查模型文件
if [ ! -d "$MODEL_PATH" ]; then
    echo "Model not found at $MODEL_PATH"
    echo "Downloading model..."
    mkdir -p ./models
    # 这里需要使用huggingface-cli或git lfs下载模型
    # huggingface-cli download $MODEL_NAME --local-dir $MODEL_PATH
    echo "Please download the model manually to $MODEL_PATH"
    exit 1
fi

# 停止现有服务
echo "Stopping existing vLLM service..."
pkill -f "vllm.entrypoints.openai.api_server" || true
sleep 2

# 启动vLLM服务
echo "Starting vLLM service..."
python -m vllm.entrypoints.openai.api_server \
    --model $MODEL_PATH \
    --served-model-name $MODEL_NAME \
    --host 0.0.0.0 \
    --port $PORT \
    --max-model-len $MAX_MODEL_LEN \
    --gpu-memory-utilization $GPU_MEMORY_UTIL \
    --trust-remote-code \
    > logs/vllm.log 2>&1 &

# 等待服务启动
echo "Waiting for service to start..."
sleep 10

# 健康检查
if curl -f http://localhost:$PORT/health > /dev/null 2>&1; then
    echo "✓ vLLM service started successfully on port $PORT"
else
    echo "✗ Failed to start vLLM service"
    echo "Check logs/vllm.log for details"
    exit 1
fi

echo "=== Deployment Complete ==="