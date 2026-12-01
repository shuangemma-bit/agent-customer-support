#提供模型

from abc import ABC,abstractmethod
from typing import Optional, Union
from langchain_core.embeddings import Embeddings
from langchain_community.chat_models.tongyi import BaseChatModel
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from utils.config_handler import rag_conf
from dotenv import load_dotenv
load_dotenv()
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

class BaseModelFactory(ABC):

    @abstractmethod
    def generator(self)->Optional[Union[Embeddings, BaseChatModel]]:
        pass

class ChatModelFactory(BaseModelFactory):
    def generator(self) ->Optional[Union[Embeddings, BaseChatModel]]:
        return ChatOpenAI(
            model=rag_conf["chat_model_name"],
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com"
        )

class EmbeddingFactory(BaseModelFactory):
    def generator(self) ->Optional[Union[Embeddings, BaseChatModel]]:
        return HuggingFaceEmbeddings(
            model_name=rag_conf["embedding_model_name"],
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )


chat_model = ChatModelFactory().generator()
embed_model = EmbeddingFactory().generator()