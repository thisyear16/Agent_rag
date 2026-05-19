from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Literal, Optional


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "intelligent-customer-service"
    APP_ENV: Literal["development", "production"] = "production"
    APP_PORT: int = 8000
    LOG_LEVEL: str = "INFO"

    # LLM Provider: 显式指定覆盖自动推导；不填则 dev->qianwen, prod->vllm
    LLM_PROVIDER: Optional[Literal["qianwen", "vllm"]] = None

    # ── 生产环境：vLLM ────────────────────────────────────────────
    VLLM_API_BASE: str = "http://localhost:8001/v1"
    VLLM_MODEL_NAME: str = "Qwen/Qwen2-7B-Instruct"
    VLLM_API_KEY: str = "EMPTY"

    # ── 开发环境：千问 API (DashScope) ───────────────────────────
    QIANWEN_API_KEY: str = "sk-b103755336e54d83b12d33cc85e0ee83"
    QIANWEN_API_BASE: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    QIANWEN_MODEL_NAME: str = "qwen-plus"

    # Embeddings
    BGE_MODEL_NAME: str = "BAAI/bge-m3"
    RERANKER_MODEL_NAME: str = "BAAI/bge-reranker-v2-m3"
    EMBEDDING_DEVICE: str = "cuda"

    # Vector Store
    CHROMA_PERSIST_DIR: str = "./data/chroma_db"
    CHROMA_COLLECTION_ECOMMERCE: str = "ecommerce_knowledge"
    CHROMA_COLLECTION_ADVERTISING: str = "advertising_knowledge"

    # LangSmith（开发环境可不填）
    LANGCHAIN_TRACING_V2: bool = False
    LANGCHAIN_ENDPOINT: str = "https://api.smith.langchain.com"
    LANGCHAIN_API_KEY: str = ""
    LANGCHAIN_PROJECT: str = "customer-service-prod"

    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    # Retrieval
    TOP_K_RETRIEVAL: int = 10
    TOP_K_RERANK: int = 3
    SIMILARITY_THRESHOLD: float = 0.7

    # Knowledge Upload
    UPLOAD_DIR: str = "./data/uploads"
    MAX_UPLOAD_SIZE: int = 20971520  # 20MB
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 100

    # LLM Parameters
    MAX_TOKENS: int = 2048
    TEMPERATURE: float = 0.7

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def effective_llm_provider(self) -> str:
        """返回实际使用的 LLM provider：开发环境默认 qianwen，生产默认 vllm"""
        if self.LLM_PROVIDER:
            return self.LLM_PROVIDER
        return "qianwen" if self.APP_ENV == "development" else "vllm"


@lru_cache()
def get_settings() -> Settings:
    return Settings()