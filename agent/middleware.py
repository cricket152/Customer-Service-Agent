from typing import Callable
from langchain.agents import AgentState
from langchain.agents.middleware import wrap_tool_call,before_model,dynamic_prompt,ModelRequest
from langchain.tools.tool_node import ToolCallRequest
from langchain_core.messages import ToolMessage
from langgraph.runtime import Runtime
from langgraph.types import Command
from utils.prompts_loader import load_report_prompt,load_main_prompt
from utils.logger_handler import logger

@wrap_tool_call      # 检测模型调用工具
def monitor_tool(
        # 请求的数据封装
        request: ToolCallRequest,
        # 执行的函数本身
        handler: Callable[[ToolCallRequest],ToolMessage | Command]
):
    logger.info(f"[Tool Message]执行工具：{request.tool_call['name']}")
    logger.info(f"[Tool Message]传入参数：{request.tool_call['args']}")

    try:
        result=handler(request)
        logger.info(f"[Tool Message]工具：{request.tool_call['name']}调用成功")

        if request.tool_call['name'] == 'fill_context_for_report' and request.runtime.context is not None:
            request.runtime.context['report']=True

        return result

    except Exception as e:
        logger.error(f"[Tool Message]工具：{request.tool_call['name']}调用失败，原因{e}")
        return ToolMessage(
            content=f"工具 {request.tool_call['name']} 调用失败：{e}",
            tool_call_id=request.tool_call["id"],
        )

@before_model
def log_before_model(
        state: AgentState,
        runtime: Runtime
):
    logger.info(f"[log_before_model]即将调用模型，带有{len(state['messages'])}条消息")

    logger.debug(f"[log_before_model]{type(state['messages'][-1]).__name__} | {state['messages'][-1].content.strip()}")

    return None

@dynamic_prompt
def report_prompt_switch(request: ModelRequest):
    context = request.runtime.context or {}
    is_report=context.get("report",False)
    if is_report:
        return load_report_prompt()

    return load_main_prompt()
