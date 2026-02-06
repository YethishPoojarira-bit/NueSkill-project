
"""RAG (Retrieval-Augmented Generation) service for course recommendations.
Handles Azure AI Search semantic search and context retrieval.
"""
import logging
from typing import List, Dict, Any, Optional
from langsmith import traceable
from azure.search.documents.models import VectorizedQuery
from app.core.config import (
    get_azure_search_client, 
    get_azure_openai_client,
    AzureSearchConfig,
    AzureOpenAIConfig
)

logger = logging.getLogger(__name__)

class RAGService:
    """Service for retrieving and processing course information using Azure AI Search."""
    
    def __init__(self):
        """Initialize RAG service with Azure clients."""
        try:
            self.search_client = get_azure_search_client()
            self.openai_client = get_azure_openai_client()
            logger.info("RAG Service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize RAG Service: {str(e)}")
            raise
    
    @traceable(name="get_embedding")
    def get_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for the given text using Azure OpenAI.
        
        Args:
            text: Input text to embed
            
        Returns:
            List of float values representing the embedding vector
        """
        try:
            response = self.openai_client.embeddings.create(
                model=AzureOpenAIConfig.EMBEDDING_DEPLOYMENT,
                input=text
            )
            embedding = response.data[0].embedding
            logger.debug(f"Generated embedding of dimension {len(embedding)}")
            return embedding
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            return []
    
    def _extract_course_info_from_content(self, content: str, links: List[str]) -> Optional[Dict[str, str]]:
        """
        Extract course title, link, and short description from content using LLM.
        
        Args:
            content: Raw content from Azure Search result
            links: List of URLs found in the content
            
        Returns:
            Dictionary with title, link, and description (2 lines max)
        """
        try:
            import re
            
            # Extract link from content or links list
            link_match = re.search(r'Link:\s*\[?(https?://[^\s\]\)]+)', content)
            course_link = link_match.group(1) if link_match else (links[0] if links else "")
            
            # Clean link
            course_link = course_link.replace('](', '').replace(')', '').strip()
            
            # Use LLM to extract clean title and generate concise description
            prompt = f"""Extract course information from this text and provide ONLY a JSON response:

Content:
{content[:800]}

Extract:
1. Course title (clean name without numbers, difficulty, or metadata)
2. A 1-2 sentence description (max 120 characters, focus on what the course teaches)

Respond with ONLY this JSON format:
{{
  "title": "Course Title",
  "description": "Brief 1-2 line description",
  "source": "Platform/Institution name if mentioned"
}}"""
            
            response = self.openai_client.chat.completions.create(
                model=AzureOpenAIConfig.MODEL,
                messages=[
                    {"role": "system", "content": "You extract course information and return only valid JSON. Be concise."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=200
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Parse JSON response
            import json
            if '```json' in result_text:
                result_text = result_text.split('```json')[1].split('```')[0].strip()
            elif '```' in result_text:
                result_text = result_text.split('```')[1].split('```')[0].strip()
            
            parsed = json.loads(result_text)
            
            return {
                "title": parsed.get("title", "Unknown Course"),
                "link": course_link,
                "description": parsed.get("description", ""),
                "source": parsed.get("source", "")
            }
            
        except Exception as e:
            logger.error(f"Error extracting course info with LLM: {str(e)}")
            # Fallback: basic extraction
            import re
            title_match = re.search(r'^\d+\.\s*([^\n:]+)', content)
            title = title_match.group(1).strip() if title_match else "Course"
            
            link_match = re.search(r'Link:\s*\[?(https?://[^\s\]\)]+)', content)
            link = link_match.group(1) if link_match else (links[0] if links else "")
            
            desc_match = re.search(r'Description:\s*([^\n]{50,120})', content)
            description = desc_match.group(1).strip() if desc_match else ""
            
            return {
                "title": title,
                "link": link.replace('](', '').replace(')', '').strip(),
                "description": description
            }
    
    def _parse_courses_from_content(self, content: str, links: List[str], query: str = "") -> List[Dict[str, str]]:
        """
        Parse course information from markdown-formatted content.
        
        Args:
            content: Markdown text containing course information
            links: List of URLs found in the content
            query: Optional search query to filter courses
            
        Returns:
            List of course dictionaries with name, url, and description
        """
        import re
        
        courses = []
        
        # Pattern to match course entries in markdown format:
        # **Course Name** - **Link**: URL - **Description**: text
        pattern = r'\*\*([^*]+)\*\*\s*-\s*\*\*Link\*\*:\s*(https?://[^\s]+)\s*-\s*\*\*Description\*\*:\s*([^*]+?)(?=\s*-\s*\*\*Key Topics\*\*|\*\*[A-Z]|$)'
        
        matches = re.finditer(pattern, content, re.DOTALL)
        
        for match in matches:
            course_name = match.group(1).strip()
            course_url = match.group(2).strip()
            description = match.group(3).strip()
            
            # Clean up description
            description = description.replace('\n', ' ').strip()
            
            courses.append({
                "course_name": course_name,
                "course_url": course_url,
                "description": description,
                "course_id": course_url  # Use URL as unique ID
            })
        
        # If no matches found, try a simpler pattern for course names with links
        if not courses and links:
            # Try to extract course names from content near links
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if line.startswith('**') and '**' in line[2:]:
                    # Extract course name
                    end_idx = line.index('**', 2)
                    course_name = line[2:end_idx].strip()
                    
                    # Look for link in current or next few lines
                    course_url = ""
                    description = ""
                    
                    for j in range(i, min(i + 5, len(lines))):
                        if 'https://' in lines[j]:
                            # Extract URL
                            url_match = re.search(r'(https?://[^\s\)]+)', lines[j])
                            if url_match:
                                course_url = url_match.group(1)
                        if 'Description' in lines[j] or 'Covers' in lines[j]:
                            description = lines[j].strip()
                    
                    if course_url:
                        courses.append({
                            "course_name": course_name,
                            "course_url": course_url,
                            "description": description,
                            "course_id": course_url
                        })
        
        # Filter courses by query relevance if query provided
        if query and courses:
            import re
            
            query_lower = query.lower()
            # Normalize query for better matching (handle special cases)
            query_normalized = query_lower.replace("c#", "csharp").replace(".net", "dotnet")
            
            # Extract key terms from query (include short terms like "c#", ".net")
            query_terms = []
            for term in query_lower.split():
                # Keep programming language identifiers even if short
                if term in ['c#', 'c++', 'f#', '.net', 'go', 'r']:
                    query_terms.append(term)
                elif len(term) > 2:
                    query_terms.append(term)
            
            # Also add normalized versions
            for term in query_normalized.split():
                if len(term) > 2 and term not in query_terms:
                    query_terms.append(term)
            
            # Score each course by relevance
            for course in courses:
                relevance = 0
                course_text = f"{course['course_name']} {course['description']}"
                course_lower = course_text.lower()
                course_normalized = course_lower.replace("c#", "csharp").replace(".net", "dotnet")
                
                # Check for exact query match
                if query_lower in course_lower or query_normalized in course_normalized:
                    relevance += 10
                
                # Check for individual term matches in original text
                for term in query_terms:
                    # Use word boundary matching for better precision
                    if re.search(r'\b' + re.escape(term) + r'\b', course_lower, re.IGNORECASE):
                        relevance += 3
                    elif term in course_lower:
                        relevance += 1
                
                # Check for partial matches (e.g., "asp.net" for ".net")
                if any(keyword in course_lower for keyword in ['asp.net', 'entity framework', 'csharp', 'c sharp']):
                    if any(term in query_lower for term in ['net', '.net', 'c#', 'csharp']):
                        relevance += 5
                
                course['query_relevance'] = relevance
            
            # Filter: Keep courses with relevance OR if we got very few results, keep all
            if len(courses) > 5:
                courses = [c for c in courses if c.get('query_relevance', 0) > 0]
            else:
                # If we only have a few courses, keep them all but still sort by relevance
                for course in courses:
                    if 'query_relevance' not in course:
                        course['query_relevance'] = 1
            
            # Sort by relevance
            courses.sort(key=lambda x: x.get('query_relevance', 0), reverse=True)
        
        logger.debug(f"Parsed {len(courses)} courses from content")
        return courses
    
    @traceable(name="semantic_search")
    def semantic_search(
        self, 
        query: str, 
        top_k: Optional[int] = None,
        use_vector_search: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Perform semantic search on Azure AI Search index.
        
        Args:
            query: User's search query
            top_k: Number of results to return (default from config)
            use_vector_search: Whether to use vector/hybrid search
            
        Returns:
            List of search results with course information
        """
        try:
            top_k = top_k or AzureSearchConfig.TOP_K
            
            search_kwargs = {
                "search_text": query,
                "top": top_k,
                "include_total_count": True,
                "search_mode": "any",  # Use 'any' for broader matching
                "query_type": "simple"  # Use simple query syntax
            }
            
            # Add vector search if enabled
            if use_vector_search:
                query_embedding = self.get_embedding(query)
                if query_embedding:
                    vector_query = VectorizedQuery(
                        vector=query_embedding,
                        k_nearest_neighbors=top_k,
                        fields="content_vector"  # Adjust field name based on your index
                    )
                    search_kwargs["vector_queries"] = [vector_query]
            
            # Perform search
            results = self.search_client.search(**search_kwargs)
            
            # Process results
            search_results = []
            for idx, result in enumerate(results):
                # Debug: Log all available fields in first result
                if idx == 0:
                    logger.info(f"Available fields in search result: {list(result.keys())}")
                
                # Extract data from the result
                content = result.get("content", "")
                links = result.get("links", [])
                course_difficulty = result.get("course_difficulty", "").strip()
                course_institution = result.get("course_institution", "").strip()
                
                # Parse course info from content using LLM
                parsed_course = self._extract_course_info_from_content(content, links)
                
                if parsed_course:
                    course_entry = {
                        "score": result.get("@search.score", 0),
                        "reranker_score": result.get("@search.reranker_score"),
                        "raw_content": content,
                        "title": parsed_course["title"],
                        "course_name": parsed_course["title"],
                        "course_url": parsed_course["link"],
                        "course_description": parsed_course["description"],
                        "course_institution": course_institution or parsed_course.get("source", ""),
                        "course_difficulty": course_difficulty,
                        "metadata": {
                            "source_file": result.get("source_file", ""),
                            "chunk_index": result.get("chunk_index", 0),
                            "word_count": result.get("word_count", 0)
                        }
                    }
                    search_results.append(course_entry)
            
            logger.info(f"Semantic search returned {len(search_results)} results for query: '{query}'")
            return search_results
            
        except Exception as e:
            logger.error(f"Error performing semantic search: {str(e)}")
            return []
    
    def build_rag_context(self, search_results: List[Dict[str, Any]]) -> str:
        """
        Build context string from search results for RAG.
        
        Args:
            search_results: List of search results from semantic_search
            
        Returns:
            Formatted context string for LLM
        """
        if not search_results:
            return "No relevant course information found."
        
        context_parts = []
        context_parts.append("=== Relevant Course Information ===\n")
        
        for idx, result in enumerate(search_results, 1):
            course_name = result.get("course_name", "Unknown Course")
            title = result.get("title", "")
            content = result.get("content", "")
            score = result.get("score", 0)
            
            context_parts.append(f"\n[Result {idx}] Course: {course_name}")
            if title:
                context_parts.append(f"Title: {title}")
            context_parts.append(f"Content: {content}")
            context_parts.append(f"Relevance Score: {score:.2f}")
            context_parts.append("-" * 50)
        
        context = "\n".join(context_parts)
        logger.debug(f"Built RAG context with {len(search_results)} results")
        return context
    
    @traceable(name="get_course_recommendations")
    def get_course_recommendations(
        self, 
        query: str, 
        top_k: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Get course recommendations based on user query using RAG.
        
        This is the main method that:
        1. Performs semantic search
        2. Builds context from results
        3. Returns structured recommendation data
        
        Args:
            query: User's query about courses
            top_k: Number of recommendations to return
            
        Returns:
            Dictionary with search results and formatted context
        """
        logger.info(f"Getting course recommendations for: '{query}'")
        
        # Perform semantic search
        search_results = self.semantic_search(query, top_k=top_k)
        
        # Build context for LLM
        context = self.build_rag_context(search_results)
        
        # Extract unique courses with enhanced information
        unique_courses = {}
        for result in search_results:
            course_name = result.get("course_name", "")
            course_url = result.get("course_url", "")
            
            if course_name and course_url and course_name not in unique_courses:
                course_id = result.get("metadata", {}).get("course_id", course_url)
                unique_courses[course_name] = {
                    "name": course_name,
                    "course_id": course_id,
                    "course_url": course_url,
                    "description": result.get("course_description", ""),
                    "relevance_score": result.get("score", 0),
                    "topics": []
                }
            
            # Collect related topics for each course
            if course_name in unique_courses:
                topic = result.get("metadata", {}).get("topic", "")
                if topic and topic not in unique_courses[course_name]["topics"]:
                    unique_courses[course_name]["topics"].append(topic)
        
        # Sort courses by relevance score and limit to top_k
        sorted_courses = sorted(
            unique_courses.values(), 
            key=lambda x: x["relevance_score"], 
            reverse=True
        )
        
        # Limit to requested number of courses
        max_courses = top_k or AzureSearchConfig.TOP_K
        limited_courses = sorted_courses[:max_courses]
        
        logger.info(f"Returning {len(limited_courses)} unique courses out of {len(sorted_courses)} total")
        
        return {
            "query": query,
            "context": context,
            "search_results": search_results,
            "recommended_courses": limited_courses,
            "total_results": len(search_results)
        }


# Singleton instance
_rag_service_instance: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    """
    Get or create singleton RAG service instance.
    
    Returns:
        RAGService instance
    """
    global _rag_service_instance
    if _rag_service_instance is None:
        _rag_service_instance = RAGService()
    return _rag_service_instance
