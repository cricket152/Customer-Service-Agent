"""
Agent调用的工具
"""
import csv
import os
import random
from datetime import datetime

from langchain_core.tools import tool
from rag.rag_summarize import RagSummarize
from utils.yaml_loader import agent_conf
from utils.get_path import get_abs_path
from utils.logger_handler import logger

userID=["1001", "1002", "1003", "1004", "1005", "1006", "1007", "1008", "1009", "1010",]
months= ["2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06","2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12", ]
rag: RagSummarize | None = None
external_data={}


def _clean_csv_field(value: str) -> str:
    return value.strip().replace("\\n", "\n")


def get_rag_service() -> RagSummarize:
    global rag
    if rag is None:
        rag = RagSummarize()
    return rag

@tool(description="检索总结向量库中的资料，返回字符串信息")
def rag_summarize(query: str)-> str:
    return get_rag_service().rag_summarize(query)

@tool(description="获取指定城市天气信息，返回字符串信息")
def get_weather(city: str)-> str:
    return f"城市{city}天气为晴，温度26℃，空气湿度50%，南风1级，AQI21，最近6小时降雨概率极低"

@tool(description="获取用户所在的城市，返回字符串信息")
def get_user_location()-> str:
    return random.choice(["北京","上海","深圳"])

@tool(description="获取用户ID，返回字符串信息")
def get_user_id()-> str:
    return random.choice(userID)

@tool(description="获取当前月份，返回字符串信息")
def get_current_month()-> str:
    return datetime.now().strftime("%Y-%m")

def generate_external_data():
    """
    提取data/external目录下的.csv文件的数据信息
    把数据信息填充到字典内
    字典格式：
    {
        user_id:{
            month:{...},
            month:{...},
            month:{...},
            ...
        },
        user_id:{
            month:{...},
            month:{...},
            month:{...},
            ...
        }
    }
    """
    if not external_data:
        external_data_path = get_abs_path(agent_conf['external_data_path'])
        # print(external_data_path)
        if not os.path.exists(external_data_path):
            raise FileNotFoundError(f"文件{external_data_path}不存在")

        with open(external_data_path,"r",encoding="utf-8",newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                user_id=_clean_csv_field(row.get("用户ID") or "")
                feature=_clean_csv_field(row.get("特征") or "")
                efficiency=_clean_csv_field(row.get("清洁效率") or "")
                consumables=_clean_csv_field(row.get("耗材") or "")
                comparison=_clean_csv_field(row.get("对比") or "")
                time=_clean_csv_field(row.get("时间") or "")

                if not user_id or not time:
                    logger.warning(f"[generate_external_data]跳过无效记录：{row}")
                    continue

                if user_id not in external_data:
                    external_data[user_id]={}

                external_data[user_id][time]={
                    "特征":feature,
                    "效率":efficiency,
                    "耗材":consumables,
                    "对比": comparison,
                }

@tool(description="从外部系统获取指定用户ID和月份的使用记录，以字符串形式返回，如果未检索到就返回空字符串")
def fetch_external_data(user_id: str,month: str)-> str:
    generate_external_data()

    try:
        data = external_data[user_id][month]
        return (
            f"用户ID：{user_id}\n"
            f"月份：{month}\n"
            f"用户特征：{data['特征']}\n"
            f"清洁效率：{data['效率']}\n"
            f"耗材状态：{data['耗材']}\n"
            f"同类对比：{data['对比']}"
        )
    except KeyError:
        logger.warning(f"[fetch_external_data]没有找到{user_id}用户在{month}月的使用记录")
        return ""

@tool(description="无入参，无返回值，模型如果想要生成报告会调用该工具，从而触发中间件为报告生成的场景注入上下文信息，为后续提示词切换提供上下文信息")
def fill_context_for_report():
    return "fill_context_for_report已被调用"
