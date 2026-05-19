from src.agents.base_agent import BaseAgent
from config.prompts import ECOMMERCE_SYSTEM_PROMPT
import logging

logger = logging.getLogger(__name__)


class EcommerceAgent(BaseAgent):
    """电商售后Agent"""

    def __init__(self):
        super().__init__(domain="ecommerce")
        logger.info("EcommerceAgent initialized")

    def get_system_prompt(self) -> str:
        """获取电商客服系统提示词"""
        return ECOMMERCE_SYSTEM_PROMPT

    def process(self, query: str, session_id: str) -> dict:
        """
        处理电商相关查询
        支持：商品咨询、退换货、订单问题、物流追踪等
        """
        logger.info(f"EcommerceAgent processing query: {query[:50]}...")

        # 调用基类的处理方法
        result = super().process(query, session_id)

        # 可以在这里添加电商特定的后处理逻辑
        # 例如：订单号识别、商品链接生成等

        return result