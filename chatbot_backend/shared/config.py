"""
Shared Configuration - Settings for the application
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# -----------------------------------------
# Azure AI Search Settings
# -----------------------------------------
AZURE_SEARCH_ENDPOINT = os.getenv("AZURE_SEARCH_ENDPOINT", "")
AZURE_SEARCH_API_KEY = os.getenv("AZURE_SEARCH_API_KEY", "")
AZURE_SEARCH_INDEX_NAME = os.getenv("AZURE_SEARCH_INDEX_NAME", "document-chunks")

# -----------------------------------------
# Azure OpenAI Settings
# -----------------------------------------
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "")
AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY", "")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")


# Default temperature
AZURE_DEFAULT_TEMPERATURE = float(os.getenv("AZURE_DEFAULT_TEMPERATURE", 0.3))

# -----------------------------------------
# .NET Backend
# -----------------------------------------
DOTNET_BACKEND_URL = os.getenv("DOTNET_BACKEND_URL", "")
DOTNET_API_KEY = os.getenv("DOTNET_API_KEY", "")

# -----------------------------------------
# Server Settings
# -----------------------------------------
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))
DEBUG = os.getenv("DEBUG", "True") == "True"

# CORS Origins - Allow all for deployment
ALLOWED_ORIGINS = ["*"]