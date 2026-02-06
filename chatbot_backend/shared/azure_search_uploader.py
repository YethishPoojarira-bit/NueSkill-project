import os
import json
from dotenv import load_dotenv
from pathlib import Path
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile,
)

# Load environment variables from .env file in project root
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class AzureSearchUploader:
    """
    Upload document chunks with metadata to Azure AI Search.
    """
    
    def __init__(self, endpoint, api_key, index_name="document-chunks"):
        """
        Initialize Azure Search uploader.
        
        Args:
            endpoint (str): Azure Search service endpoint
            api_key (str): Azure Search admin API key
            index_name (str): Name of the search index
        """
        self.endpoint = endpoint
        self.credential = AzureKeyCredential(api_key)
        self.index_name = index_name
        self.index_client = SearchIndexClient(endpoint=endpoint, credential=self.credential)
        self.search_client = SearchClient(endpoint=endpoint, index_name=index_name, credential=self.credential)
    
    def create_index(self):
        """
        Create a search index with fields for chunk content, metadata, and vector embeddings.
        """
        fields = [
            SimpleField(name="id", type=SearchFieldDataType.String, key=True),
            SearchableField(name="content", type=SearchFieldDataType.String, searchable=True),
            SearchableField(name="summary", type=SearchFieldDataType.String, searchable=True),
            SimpleField(name="source_file", type=SearchFieldDataType.String, filterable=True, facetable=True),
            SimpleField(name="chunk_index", type=SearchFieldDataType.Int32, filterable=True, sortable=True),
            SimpleField(name="total_chunks", type=SearchFieldDataType.Int32, filterable=True),
            SimpleField(name="timestamp", type=SearchFieldDataType.DateTimeOffset, filterable=True, sortable=True),
            SearchField(name="headings", type=SearchFieldDataType.Collection(SearchFieldDataType.String), searchable=True),
            SearchField(name="links", type=SearchFieldDataType.Collection(SearchFieldDataType.String), filterable=True),
            SearchField(name="keywords", type=SearchFieldDataType.Collection(SearchFieldDataType.String), searchable=True, filterable=True),
            SimpleField(name="word_count", type=SearchFieldDataType.Int32, filterable=True, sortable=True),
            SimpleField(name="char_count", type=SearchFieldDataType.Int32, filterable=True, sortable=True),
            # Course-specific metadata fields
            SimpleField(name="course_difficulty", type=SearchFieldDataType.String, filterable=True, facetable=True),
            SimpleField(name="course_title", type=SearchFieldDataType.String, searchable=True, filterable=True),
            SimpleField(name="course_type", type=SearchFieldDataType.String, filterable=True, facetable=True),
            SimpleField(name="course_number", type=SearchFieldDataType.String, filterable=True),
            SimpleField(name="course_institution", type=SearchFieldDataType.String, searchable=True, filterable=True, facetable=True),
            SearchField(name="course_titles", type=SearchFieldDataType.Collection(SearchFieldDataType.String), searchable=True),
            SearchField(name="difficulty_levels", type=SearchFieldDataType.Collection(SearchFieldDataType.String), filterable=True, facetable=True),
            SearchField(name="sources", type=SearchFieldDataType.Collection(SearchFieldDataType.String), filterable=True),
            # Vector field for semantic search
            SearchField(
                name="content_vector",
                type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                searchable=True,
                vector_search_dimensions=1536,
                vector_search_profile_name="vector-profile"
            ),
        ]
        
        # Configure vector search
        vector_search = VectorSearch(
            algorithms=[
                HnswAlgorithmConfiguration(
                    name="hnsw-config",
                    parameters={
                        "m": 4,
                        "efConstruction": 400,
                        "efSearch": 500,
                        "metric": "cosine"
                    }
                )
            ],
            profiles=[
                VectorSearchProfile(
                    name="vector-profile",
                    algorithm_configuration_name="hnsw-config"
                )
            ]
        )
        
        index = SearchIndex(name=self.index_name, fields=fields, vector_search=vector_search)
        
        try:
            result = self.index_client.create_or_update_index(index)
            print(f"Index '{self.index_name}' created/updated successfully with vector search enabled.")
            return result
        except Exception as e:
            print(f"Error creating index: {str(e)}")
            raise
    
    def get_index_schema(self):
        """
        Get the current index schema from Azure Search.
        
        Returns:
            dict: Index schema information
        """
        try:
            index = self.index_client.get_index(self.index_name)
            schema = {
                'name': index.name,
                'fields': [
                    {
                        'name': field.name,
                        'type': str(field.type),
                        'searchable': getattr(field, 'searchable', False),
                        'filterable': getattr(field, 'filterable', False),
                        'sortable': getattr(field, 'sortable', False),
                        'facetable': getattr(field, 'facetable', False),
                        'key': getattr(field, 'key', False),
                        'vector_search_dimensions': getattr(field, 'vector_search_dimensions', None),
                        'vector_search_profile_name': getattr(field, 'vector_search_profile_name', None)
                    }
                    for field in index.fields
                ],
                'vector_search': {
                    'algorithms': [
                        {
                            'name': alg.name,
                            'type': str(type(alg).__name__),
                            'parameters': getattr(alg, 'parameters', {})
                        }
                        for alg in index.vector_search.algorithms
                    ] if index.vector_search else [],
                    'profiles': [
                        {
                            'name': profile.name,
                            'algorithm_configuration_name': profile.algorithm_configuration_name
                        }
                        for profile in index.vector_search.profiles
                    ] if index.vector_search else []
                } if index.vector_search else None
            }
            return schema
        except Exception as e:
            print(f"Error getting index schema: {str(e)}")
            return None
    
    def prepare_documents(self, chunks):
        """
        Prepare chunks for upload to Azure Search.
        
        Args:
            chunks (list): List of chunk dictionaries with content and metadata
            
        Returns:
            list: List of documents formatted for Azure Search
        """
        documents = []
        
        for chunk in chunks:
            metadata = chunk.get('metadata', {})
            
            # Combine regular links and markdown links for the links field
            all_links = metadata.get('links', [])
            markdown_links = metadata.get('markdown_links', [])
            if markdown_links:
                all_links.extend([ml.get('url', '') for ml in markdown_links if isinstance(ml, dict)])
            all_links = list(set(all_links))  # Remove duplicates
            
            doc = {
                'id': metadata.get('chunk_id', f"chunk_{len(documents)}"),
                'content': chunk.get('content', ''),
                'summary': metadata.get('summary', ''),
                'source_file': metadata.get('source_file', ''),
                'chunk_index': metadata.get('chunk_index', 0),
                'total_chunks': metadata.get('total_chunks', 0),
                'timestamp': metadata.get('timestamp', ''),
                'headings': metadata.get('headings', []),
                'links': all_links,
                'keywords': metadata.get('keywords', []),
                'word_count': metadata.get('word_count', 0),
                'char_count': metadata.get('char_count', 0),
                # Course-specific metadata
                'course_difficulty': metadata.get('course_difficulty', ''),
                'course_title': metadata.get('course_title', ''),
                'course_type': metadata.get('course_type', ''),
                'course_number': metadata.get('course_number', ''),
                'course_institution': metadata.get('course_institution', ''),
                'course_titles': metadata.get('course_titles', []),
                'difficulty_levels': metadata.get('difficulty_levels', []),
                'sources': metadata.get('sources', []),
            }
            
            documents.append(doc)
        
        return documents
    
    def upload_chunks(self, chunks):
        """
        Upload chunks to Azure AI Search.
        
        Args:
            chunks (list): List of chunk dictionaries with content and metadata
            
        Returns:
            dict: Upload result
        """
        try:
            documents = self.prepare_documents(chunks)
            
            # Upload documents one at a time to identify issues
            success_count = 0
            failed_count = 0
            for idx, doc in enumerate(documents, 1):
                try:
                    result = self.search_client.upload_documents(documents=[doc])
                    if result[0].succeeded:
                        success_count += 1
                        print(f"✓ Uploaded chunk {idx}/{len(documents)}")
                    else:
                        failed_count += 1
                        print(f"✗ Failed chunk {idx}: {result[0].error_message}")
                except Exception as e:
                    failed_count += 1
                    print(f"✗ Failed chunk {idx}: {str(e)}")
            
            print(f"\nUpload complete:")
            print(f"  Successful: {success_count}")
            print(f"  Failed: {failed_count}")
            
            return {
                'success_count': success_count,
                'failed_count': failed_count,
                'total': len(documents)
            }
            
            return {
                'success_count': success_count,
                'failed_count': failed_count,
                'total': len(result)
            }
        except Exception as e:
            print(f"Error uploading chunks: {str(e)}")
            raise
    
    def upload_from_json(self, json_file):
        """
        Load chunks from JSON file and upload to Azure Search.
        
        Args:
            json_file (str): Path to JSON file containing chunks
            
        Returns:
            dict: Upload result
        """
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                chunks = json.load(f)
            
            print(f"Loaded {len(chunks)} chunks from {json_file}")
            return self.upload_chunks(chunks)
        except Exception as e:
            print(f"Error loading JSON file: {str(e)}")
            raise


def upload_to_azure_search(chunks_json_file, endpoint=None, api_key=None, index_name="document-chunks"):
    """
    Convenience function to upload chunks to Azure Search.
    
    Args:
        chunks_json_file (str): Path to JSON file with chunks
        endpoint (str): Azure Search endpoint (or set AZURE_SEARCH_ENDPOINT env var)
        api_key (str): Azure Search API key (or set AZURE_SEARCH_API_KEY env var)
        index_name (str): Name of the search index
    """
    # Get credentials from environment if not provided
    endpoint = endpoint or os.getenv('AZURE_SEARCH_ENDPOINT')
    api_key = api_key or os.getenv('AZURE_SEARCH_API_KEY')
    
    if not endpoint or not api_key:
        raise ValueError("Azure Search endpoint and API key must be provided or set in environment variables")
    
    # Create uploader and upload
    uploader = AzureSearchUploader(endpoint, api_key, index_name)
    uploader.create_index()
    return uploader.upload_from_json(chunks_json_file)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "schema":
        # Fetch and display current index schema
        endpoint = os.getenv('AZURE_SEARCH_ENDPOINT')
        api_key = os.getenv('AZURE_SEARCH_API_KEY')
        index_name = os.getenv('AZURE_SEARCH_INDEX_NAME')
        
        if not endpoint or not api_key:
            print("Error: AZURE_SEARCH_ENDPOINT and AZURE_SEARCH_API_KEY environment variables must be set")
            sys.exit(1)
        
        uploader = AzureSearchUploader(endpoint, api_key, index_name)
        schema = uploader.get_index_schema()
        
        if schema:
            print(f"\n🔍 Azure AI Search Index Schema: '{index_name}'")
            print("=" * 60)
            print(f"Index Name: {schema['name']}")
            print(f"Total Fields: {len(schema['fields'])}")
            print("\n📋 Fields:")
            for field in schema['fields']:
                field_type = field['type'].replace('Edm.', '').replace('Collection(', '').replace(')', '')
                properties = []
                if field['searchable']: properties.append('searchable')
                if field['filterable']: properties.append('filterable')
                if field['sortable']: properties.append('sortable')
                if field['facetable']: properties.append('facetable')
                if field['key']: properties.append('key')
                if field['vector_search_dimensions']: 
                    properties.append(f"vector({field['vector_search_dimensions']}d)")
                
                props_str = ', '.join(properties) if properties else 'stored only'
                print(f"  • {field['name']} ({field_type}) - {props_str}")
            
            if schema.get('vector_search'):
                print(f"\n🔗 Vector Search Configuration:")
                print(f"  Algorithms: {len(schema['vector_search']['algorithms'])}")
                for alg in schema['vector_search']['algorithms']:
                    print(f"    • {alg['name']} ({alg['type']})")
                    if alg['parameters']:
                        for k, v in alg['parameters'].items():
                            print(f"      - {k}: {v}")
                
                print(f"  Profiles: {len(schema['vector_search']['profiles'])}")
                for profile in schema['vector_search']['profiles']:
                    print(f"    • {profile['name']} -> {profile['algorithm_configuration_name']}")
        else:
            print("❌ Could not retrieve index schema. Index may not exist.")
    else:
        print("Usage:")
        print("  python azure_search_uploader.py schema  # Fetch current index schema")
        print("  python azure_search_uploader.py <json_file>  # Upload chunks from JSON file")
    
    if len(sys.argv) < 2:
        print("Usage: python azure_search_uploader.py <chunks_json_file> [index_name]")
        print("\nEnvironment variables required:")
        print("  AZURE_SEARCH_ENDPOINT: Your Azure Search service endpoint")
        print("  AZURE_SEARCH_API_KEY: Your Azure Search admin API key")
        sys.exit(1)
    
    json_file = sys.argv[1]
    index_name = sys.argv[2] if len(sys.argv) > 2 else os.getenv('AZURE_SEARCH_INDEX_NAME', 'document-chunks')
    
    try:
        result = upload_to_azure_search(json_file, index_name=index_name)
        print(f"\n✓ Successfully uploaded {result['success_count']} chunks to Azure Search index '{index_name}'")
    except Exception as e:
        print(f"\n✗ Upload failed: {str(e)}")
        sys.exit(1)
