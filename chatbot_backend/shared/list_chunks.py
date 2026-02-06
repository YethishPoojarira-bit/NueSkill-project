"""
List all chunks in Azure AI Search to see what's stored
"""

import os
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file in project root
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

def get_search_client():
    """Initialize Azure Search client"""
    search_endpoint = os.getenv("AZURE_SEARCH_ENDPOINT", "").strip('"')
    search_key = os.getenv("AZURE_SEARCH_API_KEY", "").strip('"')
    index_name = os.getenv("AZURE_SEARCH_INDEX_NAME", "document-chunks").strip('"')
    
    if not search_endpoint or not search_key:
        raise ValueError("Azure Search endpoint and API key must be set in .env file")
    
    return SearchClient(
        endpoint=search_endpoint,
        index_name=index_name,
        credential=AzureKeyCredential(search_key)
    )

def list_all_chunks():
    """List all chunks in the index"""
    client = get_search_client()
    
    print("🔍 Searching for all chunks in the index...\n")
    # Don't specify select to get all fields
    results = client.search("*", top=50)
    
    chunks = []
    for doc in results:
        chunks.append(doc)
    
    if not chunks:
        print("✅ Index is empty - no chunks found.")
        return
    
    print(f"📋 Found {len(chunks)} chunks:\n")
    
    # Show first chunk to see structure
    if chunks:
        print("First chunk structure:")
        print(chunks[0])
        print("\n" + "="*60 + "\n")
    
    # Display all chunk IDs
    for i, chunk in enumerate(chunks, 1):
        chunk_id = chunk.get('id', 'N/A')
        print(f"{i}. {chunk_id}")
    print()

if __name__ == "__main__":
    print("=" * 60)
    print("Azure AI Search - List All Chunks")
    print("=" * 60)
    list_all_chunks()
