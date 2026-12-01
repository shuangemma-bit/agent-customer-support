from typing import Callable
from utils.prompt_loader import load_system_prompts, load_report_prompts
from langchain.agents import AgentState
from langchain.agents.middleware import wrap_tool_call,before_model,dynamic_prompt,ModelRequest
from langchain.tools.tool_node import ToolCallRequest
from langchain_core.messages import ToolMessage
from langgraph.runtime import Runtime
from langgraph.types import Command
from utils.logger_handler import logger
from langchain.agents.middleware import (
    wrap_tool_call,
    before_model,
    dynamic_prompt,
    ModelRequest,
    ToolCallRequest
)

#在工具执行前后插入处理逻辑
@wrap_tool_call
def monitor_tool(

        #request 工具调用请求对象
        request: ToolCallRequest,

        #负责执行工具调用的回调函数
        handler: Callable[[ToolCallRequest],ToolMessage | Command],
) -> ToolMessage | Command:

    #获取工具名称，并记录日志
    logger.info(f"[tool monitor]执行工具：{request.tool_call['name']}")

    #获取工具调用参数，并记录日志
    logger.info(f"[tool monitor]传入参数：{request.tool_call['args']}")

    try:

        #真正执行工具，获取执行结果
        result = handler(request)

        logger.info(f"[tool monitor]工具{request.tool_call['name']}调用成功")

        if request.tool_call['name'] == "fill_context_for_report":
            #修改运行时上下文中的report标记
            request.runtime.context["report"] = True

        return result

    except Exception as e:
        logger.error(f"工具{request.tool_call['name']}调用失败，原因：{str(e)}")
        raise e

#模型调用时前的日志记录.#state : Agent当前的运行状态 #runtime: Agent 运行时信息
@before_model
def log_before_model(state: AgentState, runtime: Runtime):

    # len() 计算当前消息列表中有多少条消息
    logger.info(f"[log_before_model]即将调用模型，带有{len(state['messages'])}条消息。")

    # state['messages'][-1]：获取最后一条消息
    # type()：获取消息对象的类型
    # __name__：获取类型名称
    # content：获取消息内容
    # strip()：去除字符串首尾空白字符
    logger.debug(
        f"[log_before_model]{type(state['messages'][-1]).__name__} | {state['messages'][-1].content.strip()}"
    )

    # 不修改 Agent 的状态
    # 这个中间件仅负责记录日志
    return None

#动态切换提示词
@dynamic_prompt
def report_prompt_switch(request: ModelRequest):

    is_report = request.runtime.context.get("report",False)

    if is_report:

        return load_report_prompts()

    return load_system_prompts()

