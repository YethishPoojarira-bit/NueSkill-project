import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file in project root
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# Azure Search Configuration
AZURE_SEARCH_ENDPOINT = os.getenv('AZURE_SEARCH_ENDPOINT', '').strip('"')
AZURE_SEARCH_API_KEY = os.getenv('AZURE_SEARCH_API_KEY', '').strip('"')
AZURE_SEARCH_INDEX_NAME = os.getenv('AZURE_SEARCH_INDEX_NAME', 'document-chunks').strip('"')
AZURE_SEARCH_SEMANTIC_CONFIG = os.getenv('AZURE_SEARCH_SEMANTIC_CONFIG', 'semantic-config').strip('"')

