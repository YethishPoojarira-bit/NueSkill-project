import re
import json
from datetime import datetime
from dotenv import load_dotenv
from pathlib import Path
import os

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

try:
    import tiktoken  # For accurate token counting
    TIKTOKEN_AVAILABLE = True
except ImportError:
    TIKTOKEN_AVAILABLE = False

# Azure OpenAI imports for LLM-based keyword extraction
try:
    from openai import AzureOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


def extract_metadata(text, chunk_index, total_chunks, filename):
    """
    Extract metadata from a text chunk.

    Args:
        text (str): The text chunk
        chunk_index (int): Index of the current chunk
        total_chunks (int): Total number of chunks
        filename (str): Source filename

    Returns:
        dict: Metadata including headings, links, keywords, and summary
    """
    # Sanitize filename for use in ID (replace invalid characters)
    # Extract just the filename from path and make it safe
    import os
    base_filename = os.path.basename(filename)
    safe_filename = re.sub(r'[^\w\-]', '_', base_filename)  # Replace non-word chars with underscore
    # Ensure it doesn't start with underscore or digit
    if safe_filename.startswith('_') or safe_filename[0].isdigit():
        safe_filename = 'f' + safe_filename

    metadata = {
        "chunk_id": f"{safe_filename}_chunk_{chunk_index}",
        "source_file": filename,
        "chunk_index": chunk_index,
        "total_chunks": total_chunks,
        "timestamp": datetime.utcnow().isoformat() + "Z",  # Add Z for UTC timezone
    }

    # Extract headings (markdown format: # Heading, ## Heading, etc.)
    headings = re.findall(r'^#{1,6}\s+(.+)$', text, re.MULTILINE)
    metadata["headings"] = headings if headings else []

    # Extract URLs (http/https links)
    urls = re.findall(r'https?://[^\s\)]+', text)
    metadata["links"] = list(set(urls)) if urls else []

    # Extract markdown links [text](url)
    markdown_links = re.findall(r'\[([^\]]+)\]\(([^\)]+)\)', text)
    metadata["markdown_links"] = [{"text": ml[0], "url": ml[1]} for ml in markdown_links]

    # Extract course-specific metadata
    course_titles = re.findall(r'^([A-Z][^:\n]+):\s*$', text, re.MULTILINE)
    metadata["course_titles"] = course_titles if course_titles else []

    # Extract course difficulty from "course_difficulty: X" format (second line after title)
    course_difficulty_match = re.search(r'course_difficulty:\s*(Advanced|Intermediate|Beginner|Introductory|Basic)', text, re.IGNORECASE)
    course_difficulty = course_difficulty_match.group(1) if course_difficulty_match else "Unknown"

    # Extract difficulty levels (general extraction for any standalone difficulty words)
    difficulty_patterns = r'\b(Advanced|Intermediate|Beginner|Introductory|Basic)\b'
    difficulties = re.findall(difficulty_patterns, text, re.IGNORECASE)
    metadata["difficulty_levels"] = list(set(difficulties)) if difficulties else []

    # Store the specific course difficulty
    metadata["course_difficulty"] = course_difficulty

    # Extract sources
    source_patterns = r'Source:\s*([^\n]+)'
    sources = re.findall(source_patterns, text)
    metadata["sources"] = [s.strip() for s in sources] if sources else []

    # Extract keywords using LLM (with regex fallback)
    keywords = extract_keywords_with_llm(text, max_keywords=10)
    metadata["keywords"] = keywords

    # Generate simple summary (first 2-3 sentences)
    sentences = re.split(r'[.!?]+\s+', text.strip())
    summary = '. '.join(sentences[:3]) + '.' if sentences else text[:200]
    metadata["summary"] = summary[:300]  # Limit to 300 chars

    # Add text statistics
    metadata["word_count"] = len(text.split())
    metadata["char_count"] = len(text)

    return metadata


def extract_keywords_with_llm(text, max_keywords=10):
    """
    Extract keywords using Azure OpenAI LLM for better semantic understanding.

    Args:
        text (str): Text to extract keywords from
        max_keywords (int): Maximum number of keywords to extract

    Returns:
        list: List of extracted keywords
    """
    if not OPENAI_AVAILABLE:
        print("⚠️ OpenAI not available, falling back to regex-based keyword extraction")
        return extract_keywords_regex(text, max_keywords)

    try:
        # Initialize Azure OpenAI client
        client = AzureOpenAI(
            api_key=os.getenv('AZURE_OPENAI_KEY'),
            api_version=os.getenv('AZURE_OPENAI_API_VERSION', '2024-12-01-preview'),
            azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT')
        )

        # Prepare prompt for keyword extraction
        prompt = f"""
Extract the most important and relevant keywords from the following course content.
Focus on technical terms, concepts, tools, and skills that would be valuable for search and recommendation.

Content:
{text[:2000]}  # Limit to first 2000 chars to avoid token limits

Provide {max_keywords} keywords maximum, separated by commas. Focus on:
- Technical skills and concepts
- Tools and frameworks mentioned
- Key learning outcomes
- Subject areas

Keywords:"""

        response = client.chat.completions.create(
            model=os.getenv('AZURE_OPENAI_MODEL_NAME', 'gpt-4o-mini'),
            messages=[
                {"role": "system", "content": "You are a helpful assistant that extracts relevant keywords from educational content. Provide concise, accurate keywords that capture the essence of the material."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=100,
            temperature=0.3
        )

        keywords_text = response.choices[0].message.content.strip()
        # Parse the comma-separated keywords
        keywords = [k.strip() for k in keywords_text.split(',') if k.strip()]
        return keywords[:max_keywords]

    except Exception as e:
        print(f"⚠️ LLM keyword extraction failed: {str(e)}, falling back to regex")
        return extract_keywords_regex(text, max_keywords)


def extract_keywords_regex(text, max_keywords=10):
    """
    Fallback regex-based keyword extraction.

    Args:
        text (str): Text to extract keywords from
        max_keywords (int): Maximum number of keywords to extract

    Returns:
        list: List of extracted keywords
    """
    # Simple keyword extraction (extract capitalized words and important terms)
    words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
    keywords = list(set([w for w in words if len(w) > 3]))[:max_keywords]
    return keywords


def count_tokens(text, model="gpt-3.5-turbo"):
    """
    Count actual tokens using tiktoken if available, otherwise approximate.

    Args:
        text (str): Text to count tokens for
        model (str): Model to use for tokenization

    Returns:
        int: Number of tokens
    """
    if TIKTOKEN_AVAILABLE:
        try:
            encoding = tiktoken.encoding_for_model(model)
            return len(encoding.encode(text))
        except:
            pass

    # Fallback to approximate count: ~0.75 tokens per word
    return int(len(text.split()) * 0.75)
    """
    Count actual tokens using tiktoken if available, otherwise approximate.

    Args:
        text (str): Text to count tokens for
        model (str): Model to use for tokenization

    Returns:
        int: Number of tokens
    """
    if TIKTOKEN_AVAILABLE:
        try:
            encoding = tiktoken.encoding_for_model(model)
            return len(encoding.encode(text))
        except:
            pass

    # Fallback to approximate count: ~0.75 tokens per word
    return int(len(text.split()) * 0.75)


def semantic_chunk_courses(filename, max_tokens_per_chunk=2000, overlap_tokens=0):
    """
    Semantic chunking for course content: One Course = One Chunk.
    Each course becomes its own chunk for better retrieval granularity.

    Args:
        filename (str): Path to the course file
        max_tokens_per_chunk (int): Maximum tokens per chunk (set high since each course is one chunk)
        overlap_tokens (int): Tokens to overlap (0 for course-based chunking)

    Returns:
        list: List of chunk dictionaries, one per course
    """
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            content = file.read()

        # Split content into course sections using numbered course headers
        course_pattern = r'(\d+)\.\s+([^:]+):\s+(.+?)(?=\n\d+\.|$)'
        course_matches = re.findall(course_pattern, content, re.DOTALL)

        courses = []
        for match in course_matches:
            course_number = match[0]
            course_institution = match[1].strip()
            course_title = match[2].strip()

            # Extract the full course content after the header
            header_pattern = rf'{re.escape(match[0])}. {re.escape(match[1])}: {re.escape(match[2])}'
            course_start = re.search(header_pattern, content)
            if course_start:
                start_pos = course_start.end()
                # Find the next course header or end of file
                next_header = re.search(r'\n\d+\.\s+[^:]+:\s+', content[start_pos:])
                end_pos = next_header.start() + start_pos if next_header else len(content)
                course_content = content[start_pos:end_pos].strip()

                # Extract difficulty from the content - look for "course_difficulty: " pattern
                difficulty_match = re.search(r'course_difficulty:\s*(Advanced|Intermediate|Beginner|Introductory|Basic)', course_content, re.IGNORECASE)
                difficulty = difficulty_match.group(1) if difficulty_match else "Unknown"

                full_title = f"{course_institution}: {course_title}"
                full_text = f"{course_number}. {full_title}\n{course_content}"

                courses.append({
                    'number': course_number,
                    'institution': course_institution,
                    'title': course_title,
                    'difficulty': difficulty,
                    'content': course_content,
                    'full_text': full_text
                })

        # If no courses found, fall back to paragraph-based chunking
        if not courses:
            print("No course sections found, falling back to paragraph chunking...")
            return chunk_by_paragraphs(content, filename, max_tokens_per_chunk, overlap_tokens)

        # Create one chunk per course
        chunk_data_list = []
        for idx, course in enumerate(courses, 1):
            course_tokens = count_tokens(course['full_text'])

            # Check if course fits within token limit
            if course_tokens > max_tokens_per_chunk:
                print(f"⚠️ Course '{course['title']}' exceeds token limit ({course_tokens} > {max_tokens_per_chunk})")
                print("   Consider increasing max_tokens_per_chunk or splitting this course manually")
                continue

            chunk_data = {
                "content": course['full_text'],
                "metadata": extract_metadata(course['full_text'], idx, len(courses), filename)
            }

            # Add course-specific metadata (use extracted values from metadata)
            chunk_data["metadata"]["course_title"] = course['title']
            chunk_data["metadata"]["course_type"] = "individual_course"
            chunk_data["metadata"]["course_number"] = course['number']
            chunk_data["metadata"]["course_institution"] = course['institution']

            chunk_data_list.append(chunk_data)

            # Print chunk info
            print(f"\n📚 Course {idx}/{len(courses)}:")
            print(f"   Title: {course['title']}")
            print(f"   Difficulty: {course['difficulty']}")
            print(f"   Tokens: {course_tokens}")
            print(f"   Links: {len(chunk_data['metadata'].get('links', []))}")
            print("-" * 80)

        print(f"\n✅ Course-based chunking complete:")
        print(f"   Total courses found: {len(courses)}")
        print(f"   Total chunks created: {len(chunk_data_list)}")
        print(f"   Average tokens per course: {sum(count_tokens(c['content']) for c in chunk_data_list) / len(chunk_data_list):.0f}")

        return chunk_data_list

    except Exception as e:
        print(f"Error in semantic chunking: {str(e)}")
        return []


def chunk_by_paragraphs(content, filename, max_tokens_per_chunk=800, overlap_tokens=100):
    """
    Fallback chunking by paragraphs when semantic course parsing fails.

    Args:
        content (str): Text content to chunk
        filename (str): Source filename
        max_tokens_per_chunk (int): Maximum tokens per chunk
        overlap_tokens (int): Tokens to overlap

    Returns:
        list: List of chunk dictionaries
    """
    # Split by double newlines (paragraphs)
    paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]

    chunks = []
    current_chunk = []
    current_tokens = 0

    for para in paragraphs:
        para_tokens = count_tokens(para)

        if current_tokens + para_tokens > max_tokens_per_chunk and current_chunk:
            # Save current chunk
            chunk_text = '\n\n'.join(current_chunk)
            chunks.append(chunk_text)

            # Start new chunk with overlap
            overlap_text = current_chunk[-1] if current_chunk else ""
            current_chunk = [overlap_text, para] if overlap_text else [para]
            current_tokens = count_tokens('\n\n'.join(current_chunk))
        else:
            current_chunk.append(para)
            current_tokens += para_tokens

    # Add remaining chunk
    if current_chunk:
        chunk_text = '\n\n'.join(current_chunk)
        chunks.append(chunk_text)

    # Create chunk data
    chunk_data_list = []
    for idx, chunk_text in enumerate(chunks, 1):
        chunk_data = {
            "content": chunk_text,
            "metadata": extract_metadata(chunk_text, idx, len(chunks), filename)
        }
        chunk_data_list.append(chunk_data)

    return chunk_data_list


def chunk_file(filename, tokens_per_chunk=650, overlap_percentage=12.5, extract_meta=True):
    """
    Read a file and chunk its data by tokens with overlap.

    Args:
        filename (str): Path to the file to be chunked
        tokens_per_chunk (int): Target number of tokens per chunk (default: 650, range: 500-800)
        overlap_percentage (float): Percentage of overlap between chunks (default: 12.5%, range: 10-15%)
        extract_meta (bool): Whether to extract metadata from chunks (default: True)

    Returns:
        list: List of dictionaries containing chunk text and metadata
    """
    chunks = []

    try:
        with open(filename, 'r', encoding='utf-8') as file:
            content = file.read()

        # Simple token approximation: split by whitespace
        # For more accurate tokenization, use tiktoken library
        words = content.split()

        # Approximate: 1 token ≈ 0.75 words (for English text)
        words_per_chunk = int(tokens_per_chunk * 0.75)
        overlap_words = int(words_per_chunk * (overlap_percentage / 100))

        # Create chunks with overlap
        i = 0
        chunk_list = []
        while i < len(words):
            # Get chunk of words
            chunk_words = words[i:i + words_per_chunk]
            chunk_text = ' '.join(chunk_words)
            chunk_list.append(chunk_text)

            # Move forward by chunk size minus overlap
            i += (words_per_chunk - overlap_words)

        # Extract metadata for each chunk
        total_chunks = len(chunk_list)
        for idx, chunk_text in enumerate(chunk_list, 1):
            chunk_data = {
                "content": chunk_text,
                "metadata": extract_metadata(chunk_text, idx, total_chunks, filename) if extract_meta else {}
            }

            chunks.append(chunk_data)

            # Print chunk info
            print(f"\nChunk {idx}/{total_chunks}:")
            print(f"  Tokens: ~{int(len(chunk_text.split()) / 0.75)}")
            print(f"  Words: {len(chunk_text.split())}")
            if extract_meta:
                print(f"  Headings: {chunk_data['metadata'].get('headings', [])}")
                print(f"  Links: {len(chunk_data['metadata'].get('links', []))}")
                print(f"  Keywords: {chunk_data['metadata'].get('keywords', [])[:5]}")
            print("-" * 80)

        print(f"\nTotal chunks created: {len(chunks)}")
        print(f"Total words: {len(words)}")
        print(f"Tokens per chunk target: {tokens_per_chunk}")
        print(f"Overlap: {overlap_percentage}%")

        return chunks

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return []
    except Exception as e:
        print(f"Error reading file: {str(e)}")
        return []
    """
    Read a file and chunk its data by tokens with overlap.
    
    Args:
        filename (str): Path to the file to be chunked
        tokens_per_chunk (int): Target number of tokens per chunk (default: 650, range: 500-800)
        overlap_percentage (float): Percentage of overlap between chunks (default: 12.5%, range: 10-15%)
        extract_meta (bool): Whether to extract metadata from chunks (default: True)
    
    Returns:
        list: List of dictionaries containing chunk text and metadata
    """
    chunks = []
    
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Simple token approximation: split by whitespace
        # For more accurate tokenization, use tiktoken library
        words = content.split()
        
        # Approximate: 1 token ≈ 0.75 words (for English text)
        words_per_chunk = int(tokens_per_chunk * 0.75)
        overlap_words = int(words_per_chunk * (overlap_percentage / 100))
        
        # Create chunks with overlap
        i = 0
        chunk_list = []
        while i < len(words):
            # Get chunk of words
            chunk_words = words[i:i + words_per_chunk]
            chunk_text = ' '.join(chunk_words)
            chunk_list.append(chunk_text)
            
            # Move forward by chunk size minus overlap
            i += (words_per_chunk - overlap_words)
        
        # Extract metadata for each chunk
        total_chunks = len(chunk_list)
        for idx, chunk_text in enumerate(chunk_list, 1):
            chunk_data = {
                "content": chunk_text,
                "metadata": extract_metadata(chunk_text, idx, total_chunks, filename) if extract_meta else {}
            }
            
            chunks.append(chunk_data)
            
            # Print chunk info
            print(f"\nChunk {idx}/{total_chunks}:")
            print(f"  Tokens: ~{int(len(chunk_text.split()) / 0.75)}")
            print(f"  Words: {len(chunk_text.split())}")
            if extract_meta:
                print(f"  Headings: {chunk_data['metadata'].get('headings', [])}")
                print(f"  Links: {len(chunk_data['metadata'].get('links', []))}")
                print(f"  Keywords: {chunk_data['metadata'].get('keywords', [])[:5]}")
            print("-" * 80)
        
        print(f"\nTotal chunks created: {len(chunks)}")
        print(f"Total words: {len(words)}")
        print(f"Tokens per chunk target: {tokens_per_chunk}")
        print(f"Overlap: {overlap_percentage}%")
        
        return chunks
    
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return []
    except Exception as e:
        print(f"Error reading file: {str(e)}")
        return []


def save_chunks_to_json(chunks, output_file):
    """
    Save chunks with metadata to a JSON file.
    
    Args:
        chunks (list): List of chunk dictionaries
        output_file (str): Path to output JSON file
    """
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, indent=2, ensure_ascii=False)
        print(f"\nChunks saved to: {output_file}")
    except Exception as e:
        print(f"Error saving JSON: {str(e)}")


if __name__ == "__main__":
    import sys
    import os

    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        method = sys.argv[2] if len(sys.argv) > 2 else "semantic"
        tokens_per_chunk = int(sys.argv[3]) if len(sys.argv) > 3 else 2000 if method == "semantic" else 650
        overlap = int(sys.argv[4]) if len(sys.argv) > 4 else 0 if method == "semantic" else 100

        print(f"🔄 Chunking file: {file_path}")
        print(f"📊 Method: {method}")
        print(f"🎯 Target tokens per chunk: {tokens_per_chunk}")
        print(f"🔗 Overlap tokens: {overlap}")
        print("=" * 80)

        # Choose chunking method
        if method.lower() == "semantic":
            chunks = semantic_chunk_courses(file_path, tokens_per_chunk, overlap)
        elif method.lower() == "word":
            # Use legacy word-based chunking
            overlap_percentage = (overlap / tokens_per_chunk) * 100  # Convert to percentage
            chunks = chunk_file(file_path, tokens_per_chunk, overlap_percentage)
        else:
            print(f"Unknown method: {method}. Use 'semantic' or 'word'")
            sys.exit(1)

        # Save to JSON in chunks directory
        if chunks:
            # Get the directory where this script is located
            script_dir = os.path.dirname(os.path.abspath(__file__))
            chunks_dir = os.path.join(script_dir, 'chunks')

            # Create chunks directory if it doesn't exist
            os.makedirs(chunks_dir, exist_ok=True)

            # Generate output filename
            base_name = os.path.basename(file_path).rsplit('.', 1)[0]
            method_suffix = f"_{method}"
            output_file = os.path.join(chunks_dir, f'{base_name}_chunks{method_suffix}.json')

            save_chunks_to_json(chunks, output_file)
    else:
        print("Usage: python file_chunker.py <filename> [method] [tokens_per_chunk] [overlap_tokens]")
        print("  method: 'semantic' (default) or 'word'")
        print("  tokens_per_chunk: 500-2000 (default: 2000 for semantic, 650 for word)")
        print("  overlap_tokens: 0-200 (default: 0 for semantic, 100 for word)")
        print("\nExamples:")
        print("  python file_chunker.py course_file.txt")
        print("  python file_chunker.py course_file.txt semantic 2000 0")
        print("  python file_chunker.py course_file.txt word 650 12.5")
        print("\nOutput: Chunks will be saved to ./chunks/<filename>_chunks_<method>.json")
