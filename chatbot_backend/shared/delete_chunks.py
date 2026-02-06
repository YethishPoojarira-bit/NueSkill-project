"""
Delete chunks from Azure AI Search
Supports deleting all chunks or chunks from specific source files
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

def delete_all_chunks():
    """Delete all chunks from the index"""
    client = get_search_client()
    
    print("🔍 Searching for all chunks...")
    results = client.search("*", select="id")
    
    # Collect all document IDs
    docs_to_delete = []
    count = 0
    for doc in results:
        docs_to_delete.append({"id": doc["id"]})
        count += 1
    
    if count == 0:
        print("✅ No chunks found in the index.")
        return
    
    print(f"📋 Found {count} chunks to delete.")
    
    # Delete in batches (Azure Search limit: 1000 per batch)
    batch_size = 1000
    for i in range(0, len(docs_to_delete), batch_size):
        batch = docs_to_delete[i:i + batch_size]
        client.delete_documents(documents=batch)
        print(f"🗑️  Deleted batch {i//batch_size + 1} ({len(batch)} documents)")
    
    print(f"✅ Successfully deleted all {count} chunks from the index.")

def delete_chunks_by_source(source_filename):
    """Delete chunks from a specific source file"""
    client = get_search_client()
    
    print(f"🔍 Searching for chunks from source: {source_filename}")
    # Search for all documents and filter in Python (since field is source_file)
    results = client.search("*", select="id,source_file")
    
    # Collect matching document IDs
    docs_to_delete = []
    count = 0
    for doc in results:
        if doc.get('source_file') == source_filename:
            docs_to_delete.append({"id": doc['id']})
            count += 1
    
    if count == 0:
        print(f"✅ No chunks found for source: {source_filename}")
        return
    
    print(f"📋 Found {count} chunks from {source_filename}")
    
    # Delete documents
    client.delete_documents(documents=docs_to_delete)
    print(f"✅ Successfully deleted {count} chunks from {source_filename}")

def delete_chunks_by_ids(chunk_ids):
    """Delete specific chunks by their IDs"""
    client = get_search_client()
    
    docs_to_delete = [{"id": chunk_id} for chunk_id in chunk_ids]
    client.delete_documents(documents=docs_to_delete)
    print(f"✅ Successfully deleted {len(chunk_ids)} chunks")

if __name__ == "__main__":
    import sys
    
    print("=" * 60)
    print("Azure AI Search - Chunk Deletion Utility")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "all":
            # Delete all chunks
            confirm = input("⚠️  Delete ALL chunks from the index? (yes/no): ")
            if confirm.lower() == "yes":
                delete_all_chunks()
            else:
                print("❌ Deletion cancelled.")
        
        elif sys.argv[1] == "source":
            # Delete by source filename
            if len(sys.argv) > 2:
                source_file = sys.argv[2]
                delete_chunks_by_source(source_file)
            else:
                print("❌ Error: Please provide source filename")
                print("Usage: python delete_chunks.py source <filename>")
        
        else:
            print("❌ Unknown command")
            print("Usage:")
            print("  python delete_chunks.py all                    # Delete all chunks")
            print("  python delete_chunks.py source <filename>      # Delete by source file")
    else:
        # Interactive mode
        print("\nOptions:")
        print("1. Delete ALL chunks from index")
        print("2. Delete chunks from specific source file")
        print("3. Exit")
        
        choice = input("\nEnter choice (1-3): ")
        
        if choice == "1":
            confirm = input("⚠️  Delete ALL chunks? This cannot be undone. Type 'DELETE' to confirm: ")
            if confirm == "DELETE":
                delete_all_chunks()
            else:
                print("❌ Deletion cancelled.")
        
        elif choice == "2":
            source = input("Enter source filename (e.g., course_recommendation.txt): ")
            delete_chunks_by_source(source)
        
        elif choice == "3":
            print("👋 Exiting...")
        
        else:
            print("❌ Invalid choice")
