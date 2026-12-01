# 提供聊天模型和向量模型

import os
from pathlib import Path
from abc import ABC, abstractmethod
from typing import Optional, Union

from langchain_core.embeddings import Embeddings
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI

from utils.config_handler import rag_conf
from dotenv import load_dotenv


# 加载项目根目录下的 .env 文件
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)


# 抽象模型工厂
class BaseModelFactory(ABC):

    @abstractmethod
    def generator(self) -> Optional[Union[Embeddings, BaseChatModel]]:
        pass


# 聊天模型工厂
class ChatModelFactory(BaseModelFactory):

    def generator(self) -> BaseChatModel:

        return ChatOpenAI(
            model=rag_conf["chat_model_name"],
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com"
        )


# 向量模型工厂
class EmbeddingFactory(BaseModelFactory):

    def generator(self) -> Embeddings:

        return HuggingFaceEmbeddings(
            model_name=rag_conf["embedding_model_name"],
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )


# 创建模型实例
chat_model = ChatModelFactory().generator()
embed_model = EmbeddingFactory().generator()