from langgraph.graph import StateGraph, END
from src.graph.state import AgentState
from src.graph.nodes import GraphNodes
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class CustomerServiceWorkflow:
    """客服工作流"""

    def __init__(self):
        self.nodes = GraphNodes()
        self.graph = self._build_graph()
        logger.info("CustomerServiceWorkflow initialized")

    def _build_graph(self) -> StateGraph:
        """构建LangGraph工作流"""

        # 创建状态图
        workflow = StateGraph(AgentState)

        # 添加节点
        workflow.add_node("intent_recognition", self.nodes.intent_recognition_node)
        workflow.add_node("ecommerce_agent", self.nodes.ecommerce_agent_node)
        workflow.add_node("advertising_agent", self.nodes.advertising_agent_node)

        # 设置入口点
        workflow.set_entry_point("intent_recognition")

        # 添加条件边（路由）
        workflow.add_conditional_edges(
            "intent_recognition",
            self.nodes.route_decision,
            {
                "ecommerce": "ecommerce_agent",
                "advertising": "advertising_agent"
            }
        )

        # 添加结束边
        workflow.add_edge("ecommerce_agent", END)
        workflow.add_edge("advertising_agent", END)

        # 编译图
        compiled_graph = workflow.compile()

        logger.info("Graph compiled successfully")
        return compiled_graph

    def run(self, query: str, session_id: str) -> Dict[str, Any]:
        """运行工作流"""
        try:
            # 初始化状态
            initial_state: AgentState = {
                "query": query,
                "session_id": session_id,
                "intent": None,
                "intent_confidence": None,
                "intent_reasoning": None,
                "retrieved_docs": None,
                "context": None,
                "messages": [],
                "response": None,
                "agent_type": None,
                "metadata": {},
                "error": None
            }

            # 执行图
            final_state = self.graph.invoke(initial_state)

            # 构建响应
            response = {
                "query": query,
                "response": final_state.get("response", ""),
                "agent_type": final_state.get("agent_type", ""),
                "intent": final_state.get("intent", ""),
                "intent_confidence": final_state.get("intent_confidence", 0.0),
                "retrieved_docs": final_state.get("retrieved_docs", []),
                "metadata": final_state.get("metadata", {}),
                "error": final_state.get("error")
            }

            logger.info(f"Workflow completed for session: {session_id}")
            return response

        except Exception as e:
            logger.error(f"Error in workflow execution: {e}")
            return {
                "query": query,
                "response": "系统遇到错误，请稍后重试。",
                "error": str(e)
            }


# 全局单例
_workflow: Optional[CustomerServiceWorkflow] = None


def get_workflow() -> CustomerServiceWorkflow:
    """获取工作流单例"""
    global _workflow
    if _workflow is None:
        _workflow = CustomerServiceWorkflow()
    return _workflow