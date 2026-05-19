from typing import Dict, Any
from src.graph.state import AgentState
from src.models.llm_client import get_llm_client
from src.vectorstore.retriever import get_retriever
from src.agents.ecommerce_agent import EcommerceAgent
from src.agents.advertising_agent import AdvertisingAgent
from config.prompts import INTENT_CLASSIFICATION_PROMPT
import logging
import json

logger = logging.getLogger(__name__)


class GraphNodes:
    """LangGraph节点定义"""

    def __init__(self):
        self.llm = get_llm_client()
        self.ecommerce_agent = EcommerceAgent()
        self.advertising_agent = AdvertisingAgent()

    def intent_recognition_node(self, state: AgentState) -> AgentState:
        """意图识别节点"""
        logger.info(f"Intent recognition for query: {state['query']}")

        try:
            # 构建提示词
            prompt = INTENT_CLASSIFICATION_PROMPT.format(query=state['query'])

            # 调用LLM
            response = self.llm.generate(
                prompt=prompt,
                temperature=0.1,
                max_tokens=200
            )

            # 解析JSON响应
            try:
                result = json.loads(response)
                state['intent'] = result.get('intent', 'ecommerce')
                state['intent_confidence'] = result.get('confidence', 0.5)
                state['intent_reasoning'] = result.get('reasoning', '')
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse intent JSON: {response}")
                # 降级策略：简单关键词匹配
                query_lower = state['query'].lower()
                if any(kw in query_lower for kw in ['广告', '投放', '素材', '账户', 'roi', 'ctr']):
                    state['intent'] = 'advertising'
                else:
                    state['intent'] = 'ecommerce'
                state['intent_confidence'] = 0.6

            logger.info(
                f"Intent: {state['intent']}, "
                f"Confidence: {state['intent_confidence']}"
            )

            # 更新元数据
            state['metadata']['intent_recognition'] = {
                'intent': state['intent'],
                'confidence': state['intent_confidence'],
                'reasoning': state['intent_reasoning']
            }

        except Exception as e:
            logger.error(f"Error in intent recognition: {e}")
            state['intent'] = 'ecommerce'  # 默认电商
            state['error'] = str(e)

        return state

    def ecommerce_agent_node(self, state: AgentState) -> AgentState:
        """电商Agent节点"""
        logger.info("Processing with E-commerce Agent")

        try:
            response = self.ecommerce_agent.process(
                query=state['query'],
                session_id=state['session_id']
            )

            state['response'] = response['answer']
            state['retrieved_docs'] = response.get('retrieved_docs', [])
            state['agent_type'] = 'ecommerce'

            # 更新元数据
            state['metadata']['agent_processing'] = {
                'agent_type': 'ecommerce',
                'doc_count': len(state['retrieved_docs'])
            }

        except Exception as e:
            logger.error(f"Error in ecommerce agent: {e}")
            state['response'] = "抱歉，处理您的请求时遇到了问题。请稍后再试或联系人工客服。"
            state['error'] = str(e)

        return state

    def advertising_agent_node(self, state: AgentState) -> AgentState:
        """广告Agent节点"""
        logger.info("Processing with Advertising Agent")

        try:
            response = self.advertising_agent.process(
                query=state['query'],
                session_id=state['session_id']
            )

            state['response'] = response['answer']
            state['retrieved_docs'] = response.get('retrieved_docs', [])
            state['agent_type'] = 'advertising'

            # 更新元数据
            state['metadata']['agent_processing'] = {
                'agent_type': 'advertising',
                'doc_count': len(state['retrieved_docs'])
            }

        except Exception as e:
            logger.error(f"Error in advertising agent: {e}")
            state['response'] = "抱歉，处理您的广告咨询时遇到了问题。请稍后再试。"
            state['error'] = str(e)

        return state

    def route_decision(self, state: AgentState) -> str:
        """路由决策"""
        intent = state.get('intent', 'ecommerce')
        confidence = state.get('intent_confidence', 0.0)

        logger.info(f"Routing to {intent} agent (confidence: {confidence})")

        # 可以在这里添加置信度阈值判断
        if confidence < 0.5:
            logger.warning(f"Low confidence: {confidence}, using default route")

        return intent