"""
Upload chunks with embeddings to Azure Search
"""

import sys
from pathlib import Path

# Add shared to path
sys.path.append(str(Path(__file__).parent))

from azure_search_uploader import AzureSearchUploader
from embedding_generator import EmbeddingGenerator
from search_config import AZURE_SEARCH_ENDPOINT, AZURE_SEARCH_API_KEY, AZURE_SEARCH_INDEX_NAME
import json


def upload_with_embeddings(chunks_file='chunks_output.json'):
    """
    Upload chunks with generated embeddings to Azure Search
    
    Args:
        chunks_file: Path to JSON file containing chunks
    """
    print("=" * 100)
    print("UPLOADING CHUNKS WITH EMBEDDINGS TO AZURE SEARCH")
    print("=" * 100)
    
    # Load chunks from JSON
    print(f"\n📂 Loading chunks from: {chunks_file}")
    try:
        with open(chunks_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Handle both formats: list of chunks or dict with 'chunks' key
            if isinstance(data, list):
                chunks = data
            else:
                chunks = data.get('chunks', [])
        print(f"✅ Loaded {len(chunks)} chunks")
    except FileNotFoundError:
        print(f"❌ Error: File '{chunks_file}' not found")
        return
    
    # Initialize embedding generator
    print("\n🔧 Initializing embedding generator...")
    embedding_gen = EmbeddingGenerator()
    print(f"✅ Embedding model ready (dimensions: {embedding_gen.dimensions})")
    
    # Generate embeddings for all chunks
    print(f"\n🧮 Generating embeddings for {len(chunks)} chunks...")
    texts_to_embed = [chunk['content'] for chunk in chunks]
    embeddings = embedding_gen.generate_embeddings(texts_to_embed, batch_size=16)
    print(f"✅ Generated {len(embeddings)} embeddings")
    
    # Add embeddings to chunks
    print("\n📦 Adding embeddings to chunks...")
    for i, chunk in enumerate(chunks):
        chunk['content_vector'] = embeddings[i]
    print("✅ Embeddings added to all chunks")
    
    # Initialize Azure Search uploader
    print("\n🔧 Initializing Azure Search uploader...")
    uploader = AzureSearchUploader(
        endpoint=AZURE_SEARCH_ENDPOINT,
        api_key=AZURE_SEARCH_API_KEY,
        index_name=AZURE_SEARCH_INDEX_NAME
    )
    
    # Create/update index with vector search support
    print(f"\n🏗️  Creating/updating index: {AZURE_SEARCH_INDEX_NAME}")
    uploader.create_index()
    
    # Upload chunks with embeddings
    print(f"\n⬆️  Uploading {len(chunks)} chunks with embeddings...")
    result = uploader.upload_chunks(chunks)
    
    print("\n" + "=" * 100)
    print("UPLOAD SUMMARY")
    print("=" * 100)
    print(f"✅ Total chunks processed: {len(chunks)}")
    print(f"✅ Successfully uploaded: {result.get('uploaded_count', result.get('successful', 0))}")
    if result.get('failed_count', result.get('failed', 0)) > 0:
        print(f"❌ Failed: {result.get('failed_count', result.get('failed', 0))}")
    print(f"📊 Index: {AZURE_SEARCH_INDEX_NAME}")
    print(f"🔍 Search type: Hybrid (keyword + vector)")
    print("=" * 100)


if __name__ == "__main__":
    import sys
    
    # Check if custom chunks file provided
    if len(sys.argv) > 1:
        chunks_file = sys.argv[1]
    else:
        chunks_file = 'chunks_output.json'
    
    upload_with_embeddings(chunks_file)
