from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class QueryRequest(BaseModel):
    """查询请求"""
    query: str = Field(..., description="用户查询内容", min_length=1, max_length=1000)
    session_id: Optional[str] = Field(None, description="会话ID")

    class Config:
        json_schema_extra = {
            "example": {
                "query": "我想退货，请问退货政策是什么？",
                "session_id": "user_123_session_456"
            }
        }


class DocumentInfo(BaseModel):
    """检索文档信息"""
    content: str
    metadata: Dict[str, Any]
    vector_distance: float
    rerank_score: float
    source: str


class QueryResponse(BaseModel):
    """查询响应"""
    query: str
    response: str
    agent_type: str
    intent: str
    intent_confidence: float
    retrieved_docs: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)

    class Config:
        json_schema_extra = {
            "example": {
                "query": "我想退货，请问退货政策是什么？",
                "response": "根据我们的退货政策...",
                "agent_type": "ecommerce",
                "intent": "ecommerce",
                "intent_confidence": 0.95,
                "retrieved_docs": [],
                "metadata": {},
                "error": None,
                "timestamp": "2024-01-01T12:00:00"
            }
        }


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.now)


class VectorStoreStats(BaseModel):
    """向量库统计信息"""
    ecommerce: Dict[str, Any]
    advertising: Dict[str, Any]


class UploadResponse(BaseModel):
    """知识库上传响应"""
    success: bool
    total_files: int
    total_chunks: int
    details: List[Dict[str, Any]]
    error: Optional[str] = None