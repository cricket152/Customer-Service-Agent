"""
Streamlit 本地对话前端。

启动方式：
S:\Conda\envs\langchainAIpy\python.exe -m streamlit run streamlit_app.py
"""
from __future__ import annotations

import streamlit as st

from agent.main import build_agent
from utils.logger_handler import logger


st.set_page_config(
    page_title="购物信息检索智能体",
    layout="wide",
    initial_sidebar_state="expanded",
)


def init_state() -> None:
    if "display_messages" not in st.session_state:
        st.session_state.display_messages = [
            {
                "role": "assistant",
                "content": "你好，我是购物信息检索智能体。可以咨询扫地/扫拖机器人选购、使用、保养、故障处理，也可以让我生成个人使用报告。",
            }
        ]
    if "agent_messages" not in st.session_state:
        st.session_state.agent_messages = []
    if "agent_context" not in st.session_state:
        st.session_state.agent_context = {"report": False}


@st.cache_resource(show_spinner="正在初始化智能体...")
def get_agent():
    return build_agent()


def extract_answer(result: dict) -> str:
    messages = result.get("messages", [])
    if not messages:
        return "没有获取到有效回复。"

    content = messages[-1].content
    return content if isinstance(content, str) else str(content)


def reset_chat() -> None:
    st.session_state.display_messages = [
        {
            "role": "assistant",
            "content": "对话已重置。你可以继续咨询扫地/扫拖机器人相关问题。",
        }
    ]
    st.session_state.agent_messages = []
    st.session_state.agent_context = {"report": False}


init_state()

with st.sidebar:
    st.title("购物信息检索智能体")
    st.caption("RAG + Tools + 使用报告生成")

    st.divider()
    st.markdown("**可咨询内容**")
    st.markdown("- 选购建议")
    st.markdown("- 使用与保养")
    st.markdown("- 故障排查")
    st.markdown("- 天气/环境适配")
    st.markdown("- 个人使用报告")

    st.divider()
    if st.button("清空对话", use_container_width=True):
        reset_chat()
        st.rerun()

st.title("购物信息检索智能体")
st.caption("面向扫地机器人和扫拖一体机器人的本地对话前端")

for message in st.session_state.display_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("请输入你的问题，例如：小户型适合哪类扫地机器人？")

if prompt:
    st.session_state.display_messages.append({"role": "user", "content": prompt})
    st.session_state.agent_messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        try:
            with st.spinner("正在检索资料并思考..."):
                result = get_agent().invoke(
                    {"messages": st.session_state.agent_messages},
                    context=st.session_state.agent_context,
                )
                st.session_state.agent_messages = result.get("messages", st.session_state.agent_messages)
                answer = extract_answer(result)

            placeholder.markdown(answer)
        except Exception as exc:
            logger.error(f"[streamlit_app]对话调用失败：{exc}", exc_info=True)
            answer = f"调用智能体失败：{exc}"
            placeholder.error(answer)

    st.session_state.display_messages.append({"role": "assistant", "content": answer})
