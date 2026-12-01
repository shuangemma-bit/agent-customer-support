#提供模型

from abc import ABC,abstractmethod
from typing import Optional, Union
from langchain_core.embeddings import Embeddings
from langchain_community.chat_models.tongyi import BaseChatModel
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.language_models import chat_models
from langchain_community.embeddings import HuggingFaceEmbeddings

from utils.config_handler import rag_conf

from dotenv import load_dotenv
load_dotenv()

class BaseModelFactory(ABC):

    @abstractmethod
    def generator(self)->Optional[Union[Embeddings, BaseChatModel]]:
        pass

class ChatModelFactory(BaseModelFactory):
    def generator(self) ->Optional[Union[Embeddings, BaseChatModel]]:
        return ChatTongyi(model=rag_conf["chat_model_name"])

class EmbeddingFactory(BaseModelFactory):
    def generator(self) ->Optional[Union[Embeddings, BaseChatModel]]:
        return HuggingFaceEmbeddings(
            model_name=rag_conf["embedding_model_name"],
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )


chat_model = ChatModelFactory().generator()
embed_model = EmbeddingFactory().generator()