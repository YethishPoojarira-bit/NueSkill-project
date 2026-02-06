"""
Embedding Generator - Generate vector embeddings using Azure OpenAI
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from openai import AzureOpenAI
from typing import List, Union

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class EmbeddingGenerator:
    """
    Generate vector embeddings using Azure OpenAI embedding models
    """
    
    def __init__(self):
        """Initialize embedding generator with Azure OpenAI client"""
        self.endpoint = os.getenv('AZURE_OPENAI_ENDPOINT', '').strip('"')
        self.api_key = os.getenv('AZURE_OPENAI_SUBSCRIPTION_KEY', '').strip('"')
        self.api_version = os.getenv('AZURE_OPENAI_API_VERSION', '').strip('"')
        self.deployment = os.getenv('AZURE_OPENAI_EMBEDDING_DEPLOYMENT', 'text-embedding-ada-002').strip('"')
        self.dimensions = int(os.getenv('AZURE_OPENAI_EMBEDDING_DIMENSIONS', '1536'))
        
        self.client = AzureOpenAI(
            api_key=self.api_key,
            api_version=self.api_version,
            azure_endpoint=self.endpoint
        )
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        
        Args:
            text: Input text to embed
            
        Returns:
            List of floats representing the embedding vector
        """
        if not text or not text.strip():
            # Return zero vector for empty text
            return [0.0] * self.dimensions
        
        try:
            response = self.client.embeddings.create(
                input=text,
                model=self.deployment
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error generating embedding: {e}")
            # Return zero vector on error
            return [0.0] * self.dimensions
    
    def generate_embeddings(self, texts: List[str], batch_size: int = 16) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batches
        
        Args:
            texts: List of input texts to embed
            batch_size: Number of texts to process in each batch
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            # Filter out empty strings
            valid_batch = [text if text.strip() else " " for text in batch]
            
            try:
                response = self.client.embeddings.create(
                    input=valid_batch,
                    model=self.deployment
                )
                
                batch_embeddings = [item.embedding for item in response.data]
                embeddings.extend(batch_embeddings)
                
                print(f"Generated embeddings for batch {i//batch_size + 1}/{(len(texts)-1)//batch_size + 1}")
                
            except Exception as e:
                print(f"Error generating embeddings for batch: {e}")
                # Add zero vectors for failed batch
                embeddings.extend([[0.0] * self.dimensions] * len(batch))
        
        return embeddings
    
    def generate_query_embedding(self, query: str) -> List[float]:
        """
        Generate embedding for a search query
        Same as generate_embedding but with explicit naming for clarity
        
        Args:
            query: Search query text
            
        Returns:
            Embedding vector for the query
        """
        return self.generate_embedding(query)


def test_embeddings():
    """Test embedding generation"""
    generator = EmbeddingGenerator()
    
    # Test single embedding
    text = "What are AI agents and how do they work?"
    embedding = generator.generate_embedding(text)
    
    print(f"Text: {text}")
    print(f"Embedding dimensions: {len(embedding)}")
    print(f"First 10 values: {embedding[:10]}")
    print()
    
    # Test batch embeddings
    texts = [
        "AI agents use reasoning and planning",
        "Memory is crucial for AI agents",
        "There are different types of AI agents"
    ]
    
    embeddings = generator.generate_embeddings(texts)
    print(f"Generated {len(embeddings)} embeddings")
    for i, emb in enumerate(embeddings):
        print(f"  Text {i+1}: {len(emb)} dimensions")


if __name__ == "__main__":
    test_embeddings()
