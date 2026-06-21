"""
购物信息检索智能体入口。

负责把模型、工具和中间件组装成可运行的 LangChain Agent。
"""
from __future__ import annotations

from langchain.agents import create_agent
from langchain_core.messages import BaseMessage

from agent.middleware import log_before_model, monitor_tool, report_prompt_switch
from agent.tools.agent_tools import (
    fetch_external_data,
    fill_context_for_report,
    get_current_month,
    get_user_id,
    get_user_location,
    get_weather,
    rag_summarize,
)
from model.factory import ChatModelFactory
from utils.logger_handler import logger
from utils.prompts_loader import load_main_prompt


TOOLS = [
    rag_summarize,
    get_weather,
    get_user_location,
    get_user_id,
    get_current_month,
    fill_context_for_report,
    fetch_external_data,
]


def build_agent():
    """创建并返回可调用的购物信息检索 Agent。"""
    return create_agent(
        model=ChatModelFactory().generator(),
        tools=TOOLS,
        system_prompt=load_main_prompt(),
        middleware=[monitor_tool, log_before_model, report_prompt_switch],
        name="shopping_info_agent",
    )


def _last_message_content(messages: list[BaseMessage]) -> str:
    if not messages:
        return ""
    content = messages[-1].content
    return content if isinstance(content, str) else str(content)


def ask(question: str) -> str:
    """单次提问，返回 Agent 最终回复文本。"""
    agent = build_agent()
    result = agent.invoke(
        {"messages": [{"role": "user", "content": question}]},
        context={"report": False},
    )
    return _last_message_content(result.get("messages", []))


def chat() -> None:
    """命令行交互模式。"""
    agent = build_agent()
    messages = []
    print("购物信息检索智能体已启动，输入 exit/quit 退出。")

    while True:
        question = input("用户：").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        messages.append({"role": "user", "content": question})
        try:
            result = agent.invoke({"messages": messages}, context={"report": False})
            messages = result.get("messages", messages)
            print(f"智能体：{_last_message_content(messages)}")
        except Exception as exc:
            logger.error(f"[agent.main]智能体调用失败：{exc}", exc_info=True)
            print(f"智能体调用失败：{exc}")


if __name__ == "__main__":
    chat()
