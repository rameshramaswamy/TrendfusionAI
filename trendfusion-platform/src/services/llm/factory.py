# Azure OpenAI Client factory
from langchain.globals import set_llm_cache
from langchain.cache import InMemoryCache
from functools import lru_cache
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from src.core.config import settings

set_llm_cache(InMemoryCache())

class LLMFactory:
    """
    Factory to create configured instances of Azure OpenAI models.
    """

    @staticmethod
    @lru_cache
    def get_chat_model(temperature: float = 0.7) -> AzureChatOpenAI:
        """
        Returns the GPT-4o Chat Model.
        """
        return AzureChatOpenAI(
            azure_deployment=settings.AZURE_DEPLOYMENT_NAME_GPT4,
            openai_api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            temperature=temperature,
            streaming=True # Enable streaming for faster UI perception
        )

    @staticmethod
    @lru_cache
    def get_embeddings_model() -> AzureOpenAIEmbeddings:
        """
        Returns the Embeddings Model (Text-Embedding-3).
        """
        return AzureOpenAIEmbeddings(
            azure_deployment=settings.AZURE_DEPLOYMENT_NAME_EMBEDDINGS,
            openai_api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
        )