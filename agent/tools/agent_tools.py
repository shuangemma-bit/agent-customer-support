import os
from utils.logger_handler import logger
from langchain_core.tools import tool
from rag.rag_service import RagSummarizeService
import random
from utils.config_handler import agent_conf
from utils.path_tool import get_abs_path

# 后面调用 rag 就可以检索知识库并生成回答
rag = RagSummarizeService()


# 模拟用户 ID 列表
user_ids = [
    "1001", "1002", "1003", "1004", "1005",
    "1006", "1007", "1008", "1009", "1010"
]

# 模拟月份列表
month_arr = [
    "2025-01", "2025-02", "2025-03",
    "2025-04", "2025-05", "2025-06",
    "2025-07", "2025-08", "2025-09",
    "2025-10", "2025-11", "2025-12"
]

# 创建空字典，用于保存外部业务数据
external_data = {}

#工具1，知识库检索
@tool(description="从向量存储中检索参考资料")
def rag_summarize(query: str) -> str:

    return  rag.rag_summarize(query)

# 工具2：获取天气
@tool(description="获取指定城市的天气，以消息字符串的形式返回")
def get_weather(city: str) -> str:

    # city 是大模型传入的城市名称
    # 这里返回的是模拟天气，并没有调用真实天气 API
    return f"城市{city}天气为晴天，气温26摄氏度，空气湿度50%，南风1级，AQI21，最近6小时降雨概率极低"


# 工具3：获取用户位置
@tool(description="获取用户所在城市的名称，以纯字符串形式返回")
def get_user_location() -> str:

    # random.choice() 从列表中随机选择一个元素
    return random.choice(["深圳", "合肥", "杭州"])


# 工具4：获取用户 ID
@tool(description="获取用户的ID，以纯字符串形式返回")
def get_user_id() -> str:

    # 从用户 ID 列表中随机选择一个 ID
    return random.choice(user_ids)


# 工具5：获取当前月份
@tool(description="获取当前月份，以纯字符串形式返回")
def get_current_month() -> str:

    # 从月份列表中随机选择一个月份
    # 并不是真实的当前月份
    return random.choice(month_arr)

#加载外部数据csv
def generate_external_data():

    #判断是否为空，已经加载后就不能再加载了
    if not external_data:

        #从配置获取csv绝对路径
        external_data_path = get_abs_path(agent_conf["external_data_path"])

        #判断csv是否存在
        if not os.path.exists(external_data_path):

            #文件不存在直接抛出异常
            raise FileNotFoundError(
                f"外部数据文件{external_data_path}不存在"
            )

        with open(external_data_path, "r", encoding="utf-8") as f:

            #读取所有行，返回列表
            for line in f.readlines()[1:]:

                arr:list[str] = line.strip().split(",")

                #根据列表索引获取对应字段
                user_id: str = arr[0].replace('"', "")
                feature: str = arr[1].replace('"', "")
                efficiency: str = arr[2].replace('"', "")
                consumables: str = arr[3].replace('"', "")
                comparison: str = arr[4].replace('"', "")
                time: str = arr[5].replace('"', "")

                #如果字典中没有这个用户
                if user_id not in external_data:

                    #为这个用户创建一个空字典
                    external_data[user_id] = {}

                external_data[user_id][time] = {
                    "特征": feature,
                    "效率": efficiency,
                    "耗材": consumables,
                    "对比": comparison,
                }

#工具6:查询指定用户指定月份的使用记录
@tool(description="查询指定用户在指定月份的使用记录，月份格式为YYYY-MM")
def fetch_external_data(user_id: str, month:str)-> str:

    generate_external_data()

    try:

        return  external_data[user_id][month]

    except KeyError:

        logger.warning(
            f"[fetch_external_data]未能检索到用户：{user_id}在{month}的使用记录数据"
        )
        return ""

@tool(description="无入参，无返回值，调用后触发中间件自动为报告生成的场景动态注入上下文信息，为后续提示词切换提供上下文信息")
def fill_context_for_report():

    # 返回工具已经执行的消息
    # 真正的上下文注入和提示词切换
    # 由 Middleware 中间件完成
    return "fill_context_for_report已调用"

if __name__ =='__main__':
    print(fetch_external_data.invoke({
        "user_id": "1005",
        "month": "2025-06"
    }))
