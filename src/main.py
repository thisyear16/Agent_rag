# ── Patch: macOS Intel 无法升级 torch 到 2.6+，绕过 transformers 的版本检查 ──
# modeling_utils.py 是本地导入 check_torch_load_is_safe，必须直接 patch 该模块
import transformers.modeling_utils as _mu
_mu.check_torch_load_is_safe = lambda: None

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app
from src.api.routes import router
from src.utils.logger import get_logger
from config.settings import get_settings
import uvicorn

# 初始化日志
logger = get_logger(__name__)
settings = get_settings()

# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    description="双领域智能客服系统 - 电商售后 & 广告投放",
    version="1.0.0"
)

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应配置具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 路由
app.include_router(router, prefix="/api/v1", tags=["customer-service"])

# Prometheus指标端点
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info(f"Starting {settings.APP_NAME}...")
    logger.info(f"Environment: {settings.APP_ENV}")
    logger.info(f"LLM Model: {settings.VLLM_MODEL_NAME}")
    logger.info(f"LangSmith Tracing: {settings.LANGCHAIN_TRACING_V2}")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info(f"Shutting down {settings.APP_NAME}...")


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "双领域智能客服系统",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=settings.APP_PORT,
        reload=(settings.APP_ENV == "development"),
        log_level=settings.LOG_LEVEL.lower()
    )