from langchain.agents import create_agent
from model.factory import chat_model
from utils.prompt_loader import load_system_prompts
from agent.tools.agent_tools import rag_summarize,get_weather,get_user_location,get_user_id,get_current_month,fetch_external_data,fill_context_for_report
from agent.tools.middlewares import monitor_tool,log_before_model,report_prompt_switch
class ReactAgent:
    def __init__(self):

        self.agent = create_agent(
            model= chat_model,
            system_prompt= load_system_prompts(),
            tools=[
                    rag_summarize,
                    get_weather,
                    get_user_location,
                    get_user_id,
                    get_current_month,
                    fetch_external_data,
                    fill_context_for_report
            ],
            middleware=[monitor_tool,log_before_model,report_prompt_switch],
        )

    def execute_stream(self, query:str):

        #将用户问题封装成agent需要的消息格式
        input_dict = {
            "messages":[
                {
                    "role": "user",
                    "content":query
                }
            ]
        }

        # 2. 使用 stream() 流式执行 Agent
        #
        # input_dict：传入用户消息
        #
        # stream_mode="values"：
        # 每次产生状态更新时，返回完整的当前状态
        #
        # context={"report": False}：
        # 初始化运行时上下文
        # 默认使用普通客服模式

        for chunk in self.agent.stream(
            input_dict,
            stream_mode="values",
            context={"report":False}
        ):

            latest_message = chunk["messages"][-1]

            if latest_message.content:

                # yield：逐次返回结果，并保留函数执行状态
                yield latest_message.content.strip() + "\n"

if __name__ == '__main__':

    # 创建 ReactAgent 对象
    agent = ReactAgent()

    # 执行 Agent，逐次获取输出内容
    for chunk in agent.execute_stream("给我生成我的使用报告"):

        # end=""：不额外添加换行
        # flush=True：立即输出，不等待缓冲区刷新
        print(chunk, end="", flush=True)