import sys
import os
import streamlit as st
from typing import Dict, Any

# 确保可以导入 src 包
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.agent.agent import build_agent, iter_agent_trace

st.set_page_config(page_title="自主规划 Agent", page_icon="🤖", layout="centered")

st.title("🤖 自主规划 Agent（LangGraph + Moonshot + Tools）")

with st.sidebar:
    st.markdown("**使用说明**：")
    st.markdown("- 输入问题后点击“开始执行”\n- 页面将实时展示：思考/规划、工具调用、执行进度、最终回答")

question = st.text_input("请输入你的问题：", value="今天北京天气有哪些重要新闻？")
run = st.button("开始执行", type="primary")

if run and question.strip():
    app = build_agent()

    thinking_box = st.empty()
    tool_box = st.empty()
    result_box = st.empty()

    with st.spinner("智能体正在思考与规划…"):
        current_tool_name = None
        for event in iter_agent_trace(app, question):
            etype = event.get("type")
            if etype == "thinking":
                thinking_box.markdown(f"### 思考/规划\n{event.get('content','')}")
            elif etype == "tool_call":
                # 仅显示计划调用的工具名，不展示参数
                current_tool_name = event.get("name")
                tool_box.markdown(f"### 计划调用工具\n- 正在调用：`{current_tool_name}`，等待结果…")
                # 显示等待状态
                result_box.info(f"等待 `{current_tool_name}` 返回结果…")
            elif etype == "tool_result":
                # 不展示返回内容，仅显示完成状态
                tool_name = event.get("name") or current_tool_name or "工具"
                result_box.success(f"`{tool_name}` 执行完成，结果已处理。")
            elif etype == "final":
                st.success("执行完成")
                st.markdown(f"### 最终回答\n{event.get('content','')}")
