"""
统一管理模型
"""

import os
from abc import ABC,abstractmethod
from typing import Optional
from dotenv import load_dotenv
from langchain_community.embeddings import DashScopeEmbeddings

from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI

from utils.yaml_loader import agent_conf

load_dotenv()
api_key=os.getenv("DEEPSEEK_API_KEY")
base_url=os.getenv("DEEPSEEK_BASE_URL")


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"缺少环境变量 {name}，请在 .env 中配置后再启动项目")
    return value

class BaseModelFactory(ABC):
    @abstractmethod
    def generator(self) -> Optional[Embeddings | BaseChatModel]:
        pass

class ChatModelFactory(BaseModelFactory):
    def generator(self) -> Optional[Embeddings | BaseChatModel]:
        return ChatOpenAI(
            model=agent_conf["model_name"],
            api_key=_require_env("DEEPSEEK_API_KEY"),
            base_url=_require_env("DEEPSEEK_BASE_URL"),
            temperature=0,
            extra_body={"thinking": {"type": "disabled"}},
        )

class EmbeddingsFactory(BaseModelFactory):
    def generator(self) -> Optional[Embeddings | BaseChatModel]:
        return DashScopeEmbeddings(model=agent_conf.get("embedding_name", "text-embedding-v4"))

ChatModel=ChatModelFactory().generator()
EmbedModel=EmbeddingsFactory().generator()

if __name__ == "__main__":
    # 1. 测试聊天模型 (DeepSeek)
    print("--- 正在测试 ChatModelFactory (DeepSeek) ---")
    try:
        chat_factory = ChatModelFactory()
        chat_model = chat_factory.generator()
        if chat_model:
            # invoke 是 LangChain 调用模型的标准方法
            response = chat_model.invoke("你好，请问你是谁？")
            print(f"回答成功：{response.content}")
        else:
            print("ChatModel 创建失败！")
    except Exception as e:
        print(f"ChatModel 调用出错：{e}")

    print("\n" + "=" * 30 + "\n")

    # 2. 测试嵌入模型 (DashScope)
    print("--- 正在测试 EmbeddingsFactory (DashScope) ---")
    try:
        embed_factory = EmbeddingsFactory()
        embed_model = embed_factory.generator()
        if embed_model:
            # embed_query 将字符串转为向量
            vector = embed_model.embed_query("测试一下向量化")
            print(f"向量化成功！向量长度为: {len(vector)}")
            print(f"前5位数据: {vector[:5]}")
        else:
            print("EmbeddingsModel 创建失败！")
    except Exception as e:
        print(f"EmbeddingsModel 调用出错：{e}")
