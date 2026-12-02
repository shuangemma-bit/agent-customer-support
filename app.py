import streamlit as st
from agent.react_agent import ReactAgent

#1.设置网页标题和图标
st.set_page_config(
    page_title= "智能通 智能客服",
    page_icon = "🤖"
)

# 设置页面主标题
st.title("🤖 智扫通机器人智能客服")

# 设置页面说明文字
st.caption("基于 LangChain ReAct Agent + RAG 检索增强")

# 添加分隔线
st.divider()

# 2. 初始化 Agent
# session_state 用于保存当前用户会话中的数据
# 判断是否已经创建过 Agent
if "agent" not in st.session_state:
    # 创建 Agent 并保存
    # 避免每次页面重新运行时都创建新的 Agent
    st.session_state["agent"] = ReactAgent()

# 3. 初始化聊天记录
# 如果不存在 messages，就创建一个空列表
if "messages" not in st.session_state:
    st.session_state["messages"] = []


# 4. 展示历史聊天记录
# 遍历之前保存的所有消息
for message in st.session_state["messages"]:

    st.chat_message(message["role"]).write(message["content"])

# 5. 创建聊天输入框
# 获取用户输入的问题
prompt = st.chat_input()

# 判断用户是否提交了问题
if prompt:

    #展示用户问题
    st.chat_message("user").write(prompt)

    #将用户消息添加到历史聊天记录中
    st.session_state["messages"].append({
        "role":"user",
        "content":prompt
    })

    #创建空列表，用于保护agent返回的所有内容
    response_messages: list[str] = []

    #显示正在处理的提示信息
    with st.spinner("智能客服思考中..."):

        # 6. 调用 ReactAgent 中的 execute_stream 方法
        # prompt 是用户提出的问题
        # res_stream 是一个生成器
        res_stream = st.session_state["agent"].execute_stream(prompt)


        # 7. 定义流式输出生成器
        def stream_generator(generator, cache_list):
            """逐字流式输出，同时缓存完整响应"""

            # 遍历 Agent 返回的每一段内容
            for chunk in generator:
                # 将这一段内容保存到缓存列表
                cache_list.append(chunk)

                for char in chunk:
                    yield  char

        # 8. 在网页上流式展示 Agent 的回答
        st.chat_message("assistant").write_stream(
            stream_generator(
                res_stream,
                response_messages
            )
        )

        # 9. 保存 Agent 的完整回答
        # join() 将列表中的字符串拼接成一个字符串
        st.session_state["messages"].append({
            "role": "assistant",
            "content": "".join(response_messages)
        })

        # 10. 重新运行 Streamlit 页面
        # session_state 中保存的数据不会因此被清空
        st.rerun()
