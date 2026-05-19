from src.agents.base_agent import BaseAgent
from config.prompts import ADVERTISING_SYSTEM_PROMPT
import logging

logger = logging.getLogger(__name__)


class AdvertisingAgent(BaseAgent):
    """广告投放Agent"""

    def __init__(self):
        super().__init__(domain="advertising")
        logger.info("AdvertisingAgent initialized")

    def get_system_prompt(self) -> str:
        """获取广告投放系统提示词"""
        return ADVERTISING_SYSTEM_PROMPT

    def process(self, query: str, session_id: str) -> dict:
        """
        处理广告相关查询
        支持：数据查询、素材规则、账户操作、优化建议等
        """
        logger.info(f"AdvertisingAgent processing query: {query[:50]}...")

        # 调用基类的处理方法
        result = super().process(query, session_id)

        # 可以在这里添加广告特定的后处理逻辑
        # 例如：数据格式化、账户操作步骤生成等

        return result