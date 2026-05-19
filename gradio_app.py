import os
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

# ── Patch: macOS Intel 无法升级 torch 到 2.6+，绕过 transformers 的版本检查 ──
# modeling_utils.py 是本地导入 check_torch_load_is_safe，必须直接 patch 该模块
import transformers.modeling_utils as _mu
_mu.check_torch_load_is_safe = lambda: None

import gradio as gr
from src.graph.workflow import get_workflow
from src.vectorstore.chroma_store import get_vector_store_manager
from src.services.knowledge_uploader import get_knowledge_uploader
from src.utils.file_parser import SUPPORTED_EXTENSIONS
from src.utils.logger import get_logger
from config.prompts import INTENT_CLASSIFICATION_PROMPT
import uuid
import json

logger = get_logger(__name__)


class CustomerServiceGradioApp:
    """Gradio Web 界面（流式输出）"""
    
    def __init__(self):
        self.vector_store_manager = get_vector_store_manager()
        self.session_id = f"gradio_session_{uuid.uuid4().hex[:16]}"
        logger.info("Gradio App initialized")
    
    def stream_query(self, query: str, chat_history: list):
        """流式处理用户查询，逐步 yield 更新聊天界面"""
        if not query or not query.strip():
            yield chat_history, "等待查询...", "等待查询...", ""
            return

        try:
            logger.info(f"Streaming query: {query[:100]}...")

            # ── 阶段1：意图识别 ──
            workflow = get_workflow()
            llm = workflow.nodes.llm
            prompt = INTENT_CLASSIFICATION_PROMPT.format(query=query)
            intent_result = llm.generate(prompt=prompt, temperature=0.1, max_tokens=200)

            intent = "ecommerce"
            intent_confidence = 0.5
            intent_reasoning = ""
            try:
                parsed = json.loads(intent_result)
                intent = parsed.get('intent', 'ecommerce')
                intent_confidence = parsed.get('confidence', 0.5)
                intent_reasoning = parsed.get('reasoning', '')
            except json.JSONDecodeError:
                query_lower = query.lower()
                if any(kw in query_lower for kw in ['广告', '投放', '素材', '账户', 'roi', 'ctr']):
                    intent = 'advertising'
                intent_confidence = 0.6

            agent_type = intent
            logger.info(f"Intent: {intent}, Confidence: {intent_confidence}")

            # ── 阶段2：获取对应 Agent 并流式生成 ──
            if intent == 'advertising':
                agent = workflow.nodes.advertising_agent
            else:
                agent = workflow.nodes.ecommerce_agent

            # 初始化聊天记录（先添加用户消息，回答逐步填充）
            chat_history = chat_history or []
            chat_history.append([query, ""])
            
            metadata_info = f"**Agent 类型**: {agent_type}\n**意图**: {intent}\n**置信度**: {intent_confidence:.2%}"
            docs_info = "检索中..."
            
            # 先展示元数据和"检索中"状态
            yield chat_history, metadata_info, docs_info, ""

            # ── 流式生成 ──
            for event in agent.stream_process(query, self.session_id):
                if event["type"] == "retrieval":
                    # 检索完成，更新文档信息
                    retrieved_docs = event.get("retrieved_docs", [])
                    agent_type = event.get("agent_type", agent_type)
                    if retrieved_docs:
                        docs_info = "**检索到的文档**：\n\n"
                        for i, doc in enumerate(retrieved_docs[:3], 1):
                            content = doc.get('content', '')[:200]
                            docs_info += f"{i}. {content}...\n\n"
                    else:
                        docs_info = "未检索到相关文档"
                    
                    metadata_info = f"**Agent 类型**: {agent_type}\n**意图**: {intent}\n**置信度**: {intent_confidence:.2%}"
                    yield chat_history, metadata_info, docs_info, ""

                elif event["type"] == "token":
                    # 逐 token 更新回答
                    answer_so_far = event["answer_so_far"]
                    chat_history[-1][1] = answer_so_far
                    yield chat_history, metadata_info, docs_info, ""

                elif event["type"] == "done":
                    # 生成完成
                    chat_history[-1][1] = event["answer"]
                    yield chat_history, metadata_info, docs_info, ""

                elif event["type"] == "error":
                    chat_history[-1][1] = event.get("answer", "处理出错，请稍后重试。")
                    yield chat_history, metadata_info, docs_info, str(event.get("error", ""))

        except Exception as e:
            logger.error(f"Error in stream_query: {e}")
            chat_history = chat_history or []
            chat_history.append([query, "系统遇到错误，请稍后重试。"])
            yield chat_history, "", "", str(e)
    
    def get_vectorstore_stats(self):
        """获取向量库统计信息"""
        try:
            ecommerce_stats = self.vector_store_manager.ecommerce_store.get_collection_stats()
            advertising_stats = self.vector_store_manager.advertising_store.get_collection_stats()
            
            stats_text = f"""
**电商知识库**：
- 文档数量: {ecommerce_stats.get('count', 0)}
- 维度: {ecommerce_stats.get('dimension', 'N/A')}

**广告投放知识库**：
- 文档数量: {advertising_stats.get('count', 0)}
- 维度: {advertising_stats.get('dimension', 'N/A')}
"""
            return stats_text
        except Exception as e:
            logger.error(f"Error getting vectorstore stats: {e}")
            return f"获取统计信息失败: {str(e)}"
    
    def clear_chat(self):
        """清空聊天记录"""
        return [], "", "", ""
    
    def handle_upload(self, files, domain):
        """处理文件上传，流式反馈进度"""
        if not files:
            yield "请选择文件后上传", self._get_doc_list(domain)
            return

        uploader = get_knowledge_uploader()
        progress_text = ""
        for event in uploader.stream_upload(files, domain):
            if event["type"] == "progress":
                progress_text += f"\n⏳ [{event['stage']}] {event['message']}"
            elif event["type"] == "file_done":
                progress_text += f"\n✅ {event['message']}"
            elif event["type"] == "error":
                progress_text += f"\n❌ {event['message']}"

            yield progress_text, self._get_doc_list(domain)

        # 最终更新统计
        progress_text += "\n\n--- 上传流程结束 ---"
        yield progress_text, self._get_doc_list(domain)

    def _get_doc_list(self, domain):
        """获取指定领域的文档列表"""
        try:
            store = self.vector_store_manager.get_store(domain)
            docs = store.list_documents(limit=50)
            if not docs:
                return []
            return [[d["id"], d["content_preview"], d["source_file"]] for d in docs]
        except Exception as e:
            logger.error(f"Error getting doc list: {e}")
            return []

    def refresh_doc_list(self, domain):
        """刷新文档列表"""
        return self._get_doc_list(domain)


def create_interface():
    """创建 Gradio 界面"""
    app = CustomerServiceGradioApp()
    
    with gr.Blocks(title="双领域智能客服系统", theme=gr.themes.Soft()) as interface:
        gr.Markdown("# 🤖 双领域智能客服系统")
        gr.Markdown("### 电商售后 & 广告投放智能问答")
        
        with gr.Row():
            with gr.Column(scale=2):
                # 聊天界面
                chatbot = gr.Chatbot(
                    label="对话历史",
                    height=400,
                    show_copy_button=True
                )
                
                with gr.Row():
                    query_input = gr.Textbox(
                        label="输入您的问题",
                        placeholder="例如：我想退货，请问退货政策是什么？",
                        scale=4
                    )
                    submit_btn = gr.Button("发送", variant="primary", scale=1)
                
                with gr.Row():
                    clear_btn = gr.Button("清空对话", variant="secondary")
                
                # 错误信息显示
                error_output = gr.Textbox(
                    label="错误信息",
                    visible=False,
                    interactive=False
                )
            
            with gr.Column(scale=1):
                with gr.Tabs():
                    # Tab1: 对话信息（原有内容）
                    with gr.Tab("对话信息"):
                        metadata_output = gr.Markdown(
                            label="处理信息",
                            value="等待查询..."
                        )
                        docs_output = gr.Markdown(
                            label="检索文档",
                            value="等待查询..."
                        )
                        gr.Markdown("### 📊 知识库统计")
                        stats_output = gr.Markdown(
                            value=app.get_vectorstore_stats()
                        )
                        refresh_stats_btn = gr.Button("刷新统计", size="sm")

                    # Tab2: 知识库管理
                    with gr.Tab("知识库管理"):
                        domain_select = gr.Dropdown(
                            choices=["ecommerce", "advertising"],
                            value="ecommerce",
                            label="选择领域",
                            allow_custom_value=False
                        )
                        file_upload = gr.File(
                            label="上传文件（支持 PDF/DOCX/XLSX/MD）",
                            file_count="multiple",
                            file_types=[".pdf", ".docx", ".xlsx", ".md"]
                        )
                        upload_btn = gr.Button("上传到知识库", variant="primary")
                        upload_progress = gr.Markdown(
                            label="上传进度",
                            value="等待上传..."
                        )
                        gr.Markdown("### 📋 当前文档列表")
                        doc_list_btn = gr.Button("刷新文档列表", size="sm")
                        doc_list_output = gr.Dataframe(
                            headers=["文档ID", "内容摘要", "来源文件"],
                            label="文档列表",
                            interactive=False,
                            wrap=True
                        )
        
        # 事件绑定（stream_query 是生成器，Gradio 自动流式输出）
        submit_btn.click(
            fn=app.stream_query,
            inputs=[query_input, chatbot],
            outputs=[chatbot, metadata_output, docs_output, error_output]
        ).then(
            lambda: "",
            outputs=[query_input]
        )
        
        query_input.submit(
            fn=app.stream_query,
            inputs=[query_input, chatbot],
            outputs=[chatbot, metadata_output, docs_output, error_output]
        ).then(
            lambda: "",
            outputs=[query_input]
        )
        
        clear_btn.click(
            fn=app.clear_chat,
            outputs=[chatbot, metadata_output, docs_output, error_output]
        )
        
        refresh_stats_btn.click(
            fn=app.get_vectorstore_stats,
            outputs=[stats_output]
        )
        
        # 知识库管理事件绑定
        upload_btn.click(
            fn=app.handle_upload,
            inputs=[file_upload, domain_select],
            outputs=[upload_progress, doc_list_output]
        )
        
        doc_list_btn.click(
            fn=app.refresh_doc_list,
            inputs=[domain_select],
            outputs=[doc_list_output]
        )
        
        # 示例问题
        gr.Examples(
            examples=[
                "我想退货，请问退货政策是什么？",
                "如何进行广告投放？",
                "订单发货需要多长时间？",
                "广告预算如何分配最合理？",
                "商品质量有问题怎么处理？"
            ],
            inputs=query_input,
            label="示例问题"
        )
    
    return interface


if __name__ == "__main__":
    interface = create_interface()
    interface.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
