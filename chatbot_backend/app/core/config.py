
"""Configuration settings for the chatbot service.
Handles Azure OpenAI, Azure AI Search client initialization and constants.
"""
import os
from openai import AzureOpenAI
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure LangSmith tracing
if os.getenv("LANGSMITH_TRACING", "false").lower() == "true":
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_ENDPOINT"] = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
    os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGSMITH_API_KEY", "")
    os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGSMITH_PROJECT", "default")


class AzureOpenAIConfig:
    """Configuration for Azure OpenAI service."""
    
    AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
    API_KEY = os.getenv("AZURE_OPENAI_KEY") or os.getenv("AZURE_OPENAI_SUBSCRIPTION_KEY")
    API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")
    MODEL = os.getenv("AZURE_OPENAI_MODEL_NAME", "gpt-4o-mini")
    DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")
    TEMPERATURE = float(os.getenv("AZURE_DEFAULT_TEMPERATURE", "0.3"))
    MAX_TOKENS = int(os.getenv("OPENAI_MAX_TOKENS", "800"))
    
    # Embedding configuration
    EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002")
    EMBEDDING_MODEL = os.getenv("AZURE_OPENAI_EMBEDDING_MODEL", "text-embedding-ada-002")
    EMBEDDING_DIMENSIONS = int(os.getenv("AZURE_OPENAI_EMBEDDING_DIMENSIONS", "1536"))


class AzureSearchConfig:
    """Configuration for Azure AI Search service."""
    
    ENDPOINT = os.getenv("AZURE_SEARCH_ENDPOINT")
    API_KEY = os.getenv("AZURE_SEARCH_API_KEY")
    INDEX_NAME = os.getenv("AZURE_SEARCH_INDEX_NAME", "document-chunks")
    
    # Search parameters
    TOP_K = int(os.getenv("AZURE_SEARCH_TOP_K", "5"))
    SEMANTIC_CONFIGURATION = os.getenv("AZURE_SEARCH_SEMANTIC_CONFIG", "default")


class LangSmithConfig:
    """Configuration for LangSmith tracing and monitoring."""
    
    TRACING_ENABLED = os.getenv("LANGSMITH_TRACING", "false").lower() == "true"
    ENDPOINT = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
    API_KEY = os.getenv("LANGSMITH_API_KEY", "")
    PROJECT = os.getenv("LANGSMITH_PROJECT", "default")


class ChatbotConfig:
    """General chatbot configuration."""
    
    HOST = os.getenv("CHATBOT_HOST", "0.0.0.0")
    PORT = int(os.getenv("CHATBOT_PORT", "8000"))
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
    
    # Conversation settings
    MAX_HISTORY_LENGTH = int(os.getenv("MAX_HISTORY_LENGTH", "20"))
    

def get_azure_openai_client() -> AzureOpenAI:
    """
    Initialize and return Azure OpenAI client.
    
    Returns:
        Configured AzureOpenAI client instance
    """
    return AzureOpenAI(
        azure_endpoint=AzureOpenAIConfig.AZURE_ENDPOINT,
        api_key=AzureOpenAIConfig.API_KEY,
        api_version=AzureOpenAIConfig.API_VERSION
    )


def get_azure_search_client() -> SearchClient:
    """
    Initialize and return Azure AI Search client.
    
    Returns:
        Configured SearchClient instance for querying the index
    """
    if not AzureSearchConfig.ENDPOINT or not AzureSearchConfig.API_KEY:
        raise ValueError("Azure Search endpoint and API key must be configured")
    
    credential = AzureKeyCredential(AzureSearchConfig.API_KEY)
    
    return SearchClient(
        endpoint=AzureSearchConfig.ENDPOINT,
        index_name=AzureSearchConfig.INDEX_NAME,
        credential=credential
    )
