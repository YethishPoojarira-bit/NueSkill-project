"""
Fetch and display document chunks from Azure AI Search based on user query.
This script retrieves relevant chunks and displays them with full content.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from search_config import AZURE_SEARCH_ENDPOINT, AZURE_SEARCH_API_KEY, AZURE_SEARCH_INDEX_NAME

def fetch_chunks(query, top=5):
    """
    Fetch relevant chunks from Azure AI Search based on user query.
    
    Args:
        query (str): User search query
        top (int): Number of chunks to retrieve
        
    Returns:
        list: List of matching chunk documents
    """
    if not AZURE_SEARCH_ENDPOINT or not AZURE_SEARCH_API_KEY:
        print("❌ Error: Azure Search credentials not configured!")
        return []
    
    try:
        # Create search client
        search_client = SearchClient(
            endpoint=AZURE_SEARCH_ENDPOINT,
            index_name=AZURE_SEARCH_INDEX_NAME,
            credential=AzureKeyCredential(AZURE_SEARCH_API_KEY)
        )
        
        print(f"\n{'='*100}")
        print(f"🔍 SEARCHING FOR: '{query}'")
        print(f"{'='*100}\n")
        
        # Perform search
        results = search_client.search(
            search_text=query,
            select=["id", "content", "summary", "keywords", "headings", "links", 
                   "source_file", "chunk_index", "total_chunks", "word_count"],
            top=top,
            include_total_count=True
        )
        
        chunks = []
        for idx, result in enumerate(results, 1):
            chunk = {
                'id': result.get('id'),
                'content': result.get('content', ''),
                'summary': result.get('summary', ''),
                'keywords': result.get('keywords', []),
                'headings': result.get('headings', []),
                'links': result.get('links', []),
                'source_file': result.get('source_file', ''),
                'chunk_index': result.get('chunk_index', 0),
                'total_chunks': result.get('total_chunks', 0),
                'word_count': result.get('word_count', 0),
                'score': result.get('@search.score', 0)
            }
            chunks.append(chunk)
        
        total = results.get_count()
        print(f"📊 Found {total} total matches. Showing top {len(chunks)} results.\n")
        
        return chunks
        
    except Exception as e:
        print(f"❌ Search failed: {str(e)}")
        return []


def display_chunk(chunk, index):
    """
    Display a chunk with formatted output.
    
    Args:
        chunk (dict): Chunk document data
        index (int): Display index number
    """
    print(f"{'='*100}")
    print(f"📄 CHUNK #{index} | Relevance Score: {chunk['score']:.4f}")
    print(f"{'='*100}")
    print(f"📁 Source: {chunk['source_file']} (Chunk {chunk['chunk_index']}/{chunk['total_chunks']})")
    print(f"🆔 ID: {chunk['id']}")
    print(f"📝 Words: {chunk['word_count']}")
    
    if chunk['keywords']:
        print(f"🏷️  Keywords: {', '.join(chunk['keywords'][:10])}")
    
    if chunk['headings']:
        print(f"📑 Headings: {', '.join(chunk['headings'])}")
    
    if chunk['links']:
        print(f"🔗 Links ({len(chunk['links'])}): {', '.join(chunk['links'][:3])}")
        if len(chunk['links']) > 3:
            print(f"   ... and {len(chunk['links']) - 3} more")
    
    print(f"\n💡 SUMMARY:")
    print(f"   {chunk['summary']}")
    
    print(f"\n📖 FULL CONTENT:")
    print(f"{'-'*100}")
    print(chunk['content'])
    print(f"{'-'*100}\n")


def main():
    if len(sys.argv) < 2:
        print("Usage: python fetch_chunks.py <search_query> [num_results]")
        print("\nExamples:")
        print("  python fetch_chunks.py 'AI agents'")
        print("  python fetch_chunks.py 'reasoning' 3")
        print("  python fetch_chunks.py 'Azure' 5")
        return
    
    query = ' '.join(sys.argv[1:-1]) if len(sys.argv) > 2 and sys.argv[-1].isdigit() else ' '.join(sys.argv[1:])
    top = int(sys.argv[-1]) if len(sys.argv) > 2 and sys.argv[-1].isdigit() else 5
    
    # Fetch chunks
    chunks = fetch_chunks(query, top)
    
    if not chunks:
        print("❌ No chunks found or search failed.")
        return
    
    # Display each chunk
    for idx, chunk in enumerate(chunks, 1):
        display_chunk(chunk, idx)
    
    print(f"{'='*100}")
    print(f"✅ Displayed {len(chunks)} chunk(s) for query: '{query}'")
    print(f"{'='*100}\n")


if __name__ == "__main__":
    main()
