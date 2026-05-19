import gradio as gr

def simple_chat(message, history):
    """简化版聊天函数"""
    # 模拟响应
    responses = {
        "退货": "根据我们的退货政策，您可以在收到商品后7天内申请退货，商品需保持原包装完好。",
        "广告": "广告投放建议根据您的目标受众和预算来制定。一般建议从社交媒体平台开始。",
        "订单": "订单通常在1-3个工作日内发货，具体时间取决于商品库存和物流情况。",
        "default": "这是一个演示界面。完整功能需要配置 LLM 和向量库。"
    }
    
    # 简单匹配
    for key, response in responses.items():
        if key in message:
            return response
    
    return responses["default"]

def get_stats():
    """获取统计信息"""
    return """
**系统状态**: 演示模式

**知识库统计**:
- 电商知识库: 未连接
- 广告投放知识库: 未连接

**注意**: 完整功能需要配置 LLM API 和向量库。
"""

def clear_chat():
    """清空对话"""
    return [], "", ""

with gr.Blocks(title="双领域智能客服系统", theme=gr.themes.Soft()) as interface:
    gr.Markdown("# 🤖 双领域智能客服系统")
    gr.Markdown("### 电商售后 & 广告投放智能问答（演示版）")
    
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
            # 元数据信息
            metadata_output = gr.Markdown(
                label="处理信息",
                value="等待查询..."
            )
            
            # 统计信息
            gr.Markdown("### 📊 系统状态")
            stats_output = gr.Markdown(
                value=get_stats()
            )
            refresh_stats_btn = gr.Button("刷新状态", size="sm")
    
    # 事件绑定
    submit_btn.click(
        fn=simple_chat,
        inputs=[query_input, chatbot],
        outputs=[chatbot]
    ).then(
        lambda: "",
        outputs=[query_input]
    )
    
    query_input.submit(
        fn=simple_chat,
        inputs=[query_input, chatbot],
        outputs=[chatbot]
    ).then(
        lambda: "",
        outputs=[query_input]
    )
    
    clear_btn.click(
        fn=clear_chat,
        outputs=[chatbot, metadata_output, error_output]
    )
    
    refresh_stats_btn.click(
        fn=get_stats,
        outputs=[stats_output]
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

if __name__ == "__main__":
    interface.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
