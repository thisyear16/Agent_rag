from typing import TypedDict, Literal, Optional, List, Dict, Any
from langchain_core.messages import BaseMessage


class AgentState(TypedDict):
    """Agent状态定义"""
    # 输入
    query: str                                    # 用户查询
    session_id: str                               # 会话ID

    # 意图识别
    intent: Optional[Literal["ecommerce", "advertising"]]  # 识别的意图
    intent_confidence: Optional[float]            # 意图置信度
    intent_reasoning: Optional[str]               # 意图判断理由

    # 检索结果
    retrieved_docs: Optional[List[Dict[str, Any]]]  # 检索到的文档
    context: Optional[str]                         # 构建的上下文

    # 对话历史
    messages: List[BaseMessage]                    # 消息历史

    # 响应
    response: Optional[str]                        # 最终响应
    agent_type: Optional[str]                      # 使用的Agent类型

    # 元信息
    metadata: Dict[str, Any]                       # 元数据（追踪、日志等）
    error: Optional[str]                           # 错误信息