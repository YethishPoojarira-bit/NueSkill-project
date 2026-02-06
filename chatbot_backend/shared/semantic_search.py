"""
Semantic search using embeddings for document retrieval from Azure AI Search.
This script performs vector search and hybrid search using pre-computed embeddings.
"""

import sys
import os
from pathlib import Path
sys.path.append(str(Path(__file__).parent))

from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery
from azure.search.documents.indexes import SearchIndexClient
from azure.core.credentials import AzureKeyCredential
from search_config import AZURE_SEARCH_ENDPOINT, AZURE_SEARCH_API_KEY, AZURE_SEARCH_INDEX_NAME, AZURE_SEARCH_SEMANTIC_CONFIG
from embedding_generator import EmbeddingGenerator


class SemanticSearch:
    """
    Perform semantic search using embeddings against Azure AI Search
    """

    def __init__(self):
        self.search_client = SearchClient(
            endpoint=AZURE_SEARCH_ENDPOINT,
            index_name=AZURE_SEARCH_INDEX_NAME,
            credential=AzureKeyCredential(AZURE_SEARCH_API_KEY)
        )
        self.embedding_generator = EmbeddingGenerator()
        self.semantic_config = AZURE_SEARCH_SEMANTIC_CONFIG or "semantic-config"

    def check_semantic_config(self):
        try:
            # Try to get the semantic configuration
            from azure.search.documents.indexes import SearchIndexClient
            index_client = SearchIndexClient(
                endpoint=AZURE_SEARCH_ENDPOINT,
                credential=AzureKeyCredential(AZURE_SEARCH_API_KEY)
            )
            
            index = index_client.get_index(AZURE_SEARCH_INDEX_NAME)
            
            # Debug: Print if semantic_settings exists
            print(f"🔍 Index name: {index.name}")
            semantic_configs = getattr(index, 'semantic_settings', None)
            print(f"🔍 semantic_settings: {semantic_configs}")
            
            # Check if semantic configurations exist
            if semantic_configs and hasattr(semantic_configs, 'configurations'):
                config_names = [config.name for config in semantic_configs.configurations]
                print(f"✅ Found semantic configurations: {config_names}")
                if self.semantic_config in config_names:
                    print(f"✅ Semantic config '{self.semantic_config}' exists")
                    return True
                else:
                    print(f"❌ Semantic config '{self.semantic_config}' not found")
                    return False
            else:
                print("❌ No semantic configurations found in index")
                return False
                
        except Exception as e:
            print(f"❌ Error checking semantic config: {str(e)}")
            return False

    def vector_search(self, query, top=5, search_text=None):
        """
        Perform pure vector search using embeddings

        Args:
            query (str): Search query to embed
            top (int): Number of results to return
            search_text (str): Optional keyword search text

        Returns:
            list: Search results
        """
        # Generate embedding for the query
        query_embedding = self.embedding_generator.generate_embeddings([query])[0]

        # Create vector query
        vector_query = VectorizedQuery(
            vector=query_embedding,
            k_nearest_neighbors=top,
            fields="content_vector"
        )

        # Perform search
        results = self.search_client.search(
            search_text=search_text,  # Optional keyword search
            vector_queries=[vector_query],
            select=["id", "content", "summary", "keywords", "headings", "links",
                   "source_file", "chunk_index", "total_chunks", "word_count",
                   "course_difficulty", "course_title", "course_institution"],
            top=top,
            include_total_count=True
        )

        return list(results)

    def hybrid_search(self, query, top=5):
        """
        Perform hybrid search combining keyword and vector search with semantic ranking
        
        Args:
            query (str): Search query
            top (int): Number of results to return
            
        Returns:
            list: Search results
        """
        # Generate embedding for the query
        query_embedding = self.embedding_generator.generate_embeddings([query])[0]

        # Create vector query
        vector_query = VectorizedQuery(
            vector=query_embedding,
            k_nearest_neighbors=top,
            fields="content_vector"
        )

        # Perform hybrid search with semantic ranking
        results = self.search_client.search(
            search_text=query,  # Keyword search
            vector_queries=[vector_query],  # Vector search
            semantic_configuration_name=self.semantic_config,  # Enable semantic ranking
            top=top,
            select=["id", "content", "summary", "keywords", "headings", "links",
                   "source_file", "chunk_index", "total_chunks", "word_count",
                   "course_difficulty", "course_title", "course_institution"],
            include_total_count=True
        )

        return list(results)

    def search_with_filters(self, query, filters=None, top=5):
        """
        Perform hybrid search with filters

        Args:
            query (str): Search query
            filters (dict): Filter criteria (e.g., {"course_difficulty": "Advanced"})
            top (int): Number of results to return

        Returns:
            list: Filtered search results
        """
        # Generate embedding for the query
        query_embedding = self.embedding_generator.generate_embeddings([query])[0]

        # Create vector query
        vector_query = VectorizedQuery(
            vector=query_embedding,
            k_nearest_neighbors=top,
            fields="content_vector"
        )

        # Build filter string
        filter_str = None
        if filters:
            filter_parts = []
            for key, value in filters.items():
                if isinstance(value, str):
                    filter_parts.append(f"{key} eq '{value}'")
                else:
                    filter_parts.append(f"{key} eq {value}")
            filter_str = " and ".join(filter_parts)

        # Perform filtered search
        results = self.search_client.search(
            search_text=query,
            vector_queries=[vector_query],
            filter=filter_str,
            semantic_configuration_name=self.semantic_config,  # Enable semantic ranking
            top=top,
            select=["id", "content", "summary", "keywords", "headings", "links",
                   "source_file", "chunk_index", "total_chunks", "word_count",
                   "course_difficulty", "course_title", "course_institution"],
            include_total_count=True
        )

        return list(results)


def display_results(results, query, search_type="hybrid"):
    """
    Display search results in a formatted way

    Args:
        results: Search results from Azure
        query (str): Original search query
        search_type (str): Type of search performed
    """
    print(f"\n{'='*120}")
    print(f"🔍 {search_type.upper()} SEARCH RESULTS FOR: '{query}'")
    print(f"{'='*120}\n")

    if not results:
        print("❌ No results found.")
        return

    total_count = len(results)
    print(f"📊 Found {total_count} matches\n")

    for idx, result in enumerate(results, 1):
        print(f"{'='*100}")
        print(f"📄 RESULT #{idx}")
        print(f"{'='*100}")

        # Basic info
        print(f"🆔 ID: {result.get('id', 'N/A')}")
        print(f"📁 Source: {result.get('source_file', 'N/A')} (Chunk {result.get('chunk_index', 0)}/{result.get('total_chunks', 0)})")
        print(f"📝 Words: {result.get('word_count', 0)}")

        # Course-specific info
        course_title = result.get('course_title', '')
        course_difficulty = result.get('course_difficulty', '')
        course_institution = result.get('course_institution', '')

        if course_title:
            print(f"🎓 Course: {course_title}")
        if course_institution:
            print(f"🏫 Institution: {course_institution}")
        if course_difficulty:
            print(f"📊 Difficulty: {course_difficulty}")

        # Keywords
        keywords = result.get('keywords', [])
        if keywords:
            print(f"🏷️  Keywords: {', '.join(keywords[:8])}")
            if len(keywords) > 8:
                print(f"   ... and {len(keywords) - 8} more")

        # Links
        links = result.get('links', [])
        if links:
            print(f"🔗 Links: {len(links)} found")

        # Summary
        summary = result.get('summary', '')
        if summary:
            print(f"\n💡 SUMMARY:")
            print(f"   {summary[:200]}{'...' if len(summary) > 200 else ''}")

        # Relevance score
        score = result.get('@search.score', 0)
        reranker_score = result.get('@search.reranker_score', None)

        print(f"\n📊 SCORES:")
        print(f"   Relevance: {score:.4f}")
        if reranker_score is not None:
            print(f"   Semantic Reranker: {reranker_score:.4f}")

        print()


def main():
    if len(sys.argv) < 2:
        print("Usage: python semantic_search.py <query> [search_type] [top_k] [filters]")
        print("\nSearch Types:")
        print("  hybrid    - Combined keyword + vector search (default)")
        print("  vector    - Pure vector search only")
        print("  filtered  - Hybrid search with filters")
        print("\nExamples:")
        print("  python semantic_search.py 'machine learning courses'")
        print("  python semantic_search.py 'deep learning' vector 3")
        print("  python semantic_search.py 'AI basics' hybrid 5 'course_difficulty:Intermediate'")
        return

    query = sys.argv[1]
    search_type = sys.argv[2] if len(sys.argv) > 2 else "hybrid"
    top_k = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 5

    # Parse filters if provided
    filters = None
    if len(sys.argv) > 4:
        filter_str = sys.argv[4]
        # Simple filter parsing: "key:value,key2:value2"
        filters = {}
        for pair in filter_str.split(','):
            if ':' in pair:
                key, value = pair.split(':', 1)
                filters[key.strip()] = value.strip()

    # Initialize semantic search
    try:
        search = SemanticSearch()
        print(f"🔧 Using semantic configuration: {search.semantic_config}")
        
        # Check if semantic configuration exists
        semantic_available = search.check_semantic_config()
        if not semantic_available:
            print("⚠️  Warning: Semantic configuration not found. Search will use keyword + vector only.")
        
    except Exception as e:
        print(f"❌ Error initializing search: {str(e)}")
        return

    # Perform search based on type
    try:
        if search_type == "vector":
            results = search.vector_search(query, top=top_k)
            display_results(results, query, "vector")

        elif search_type == "filtered":
            results = search.search_with_filters(query, filters, top=top_k)
            display_results(results, query, "filtered")

        else:  # hybrid (default)
            results = search.hybrid_search(query, top=top_k)
            display_results(results, query, "hybrid")

    except Exception as e:
        print(f"❌ Search failed: {str(e)}")


if __name__ == "__main__":
    main()