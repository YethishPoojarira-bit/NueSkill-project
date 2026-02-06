"""
Utility functions for formatting chatbot responses.
"""
import re
from typing import List, Dict, Any


def format_markdown_for_chat(text: str) -> str:
    """
    Format markdown text for better display in chat.
    Ensures proper spacing and line breaks.
    
    Args:
        text: Raw markdown text
        
    Returns:
        Formatted text with proper spacing
    """
    # Ensure double line breaks before headers
    text = re.sub(r'\n(#{1,6}\s)', r'\n\n\1', text)
    
    # Ensure double line breaks before bullet points
    text = re.sub(r'\n([*-]\s)', r'\n\n\1', text)
    
    # Clean up multiple consecutive line breaks (max 2)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip()


def create_course_card_markdown(
    course_name: str,
    course_url: str,
    description: str = "",
    topics: List[str] = None,
    index: int = 1
) -> str:
    """
    Create a formatted markdown card for a course.
    
    Args:
        course_name: Name of the course
        course_url: URL to the course page
        description: Course description
        topics: List of topics covered
        index: Course index number
        
    Returns:
        Formatted markdown string for the course
    """
    # Clean description: remove metadata lines and limit to 1-2 lines
    if description:
        # Remove lines starting with metadata patterns
        lines = description.split('\n')
        clean_lines = []
        for line in lines:
            line = line.strip()
            if not any(line.lower().startswith(prefix) for prefix in [
                'course_difficulty:', 'link:', 'source:', 'description:', 
                'skill tags:', '🏫', '📊', '🏷️', '🔗', 'difficulty:'
            ]):
                clean_lines.append(line)
        
        description = ' '.join(clean_lines).strip()
        # Limit to 1-2 lines (approximately 120 characters)
        if len(description) > 120:
            description = description[:117] + "..."
    
    # Make the title clickable as H3 heading
    card = f"### [{course_name}]({course_url})\n\n"
    
    # Add description
    if description:
        card += f"{description}\n\n"
    
    return card


def format_course_recommendations(
    intro_text: str,
    courses: List[Dict[str, Any]],
    base_url: str = ""
) -> str:
    """
    Format a complete course recommendation response with markdown.
    
    Args:
        intro_text: Introduction text explaining the recommendations
        courses: List of course dictionaries with name, url, description, topics
        base_url: Base URL for the learning portal (optional)
        
    Returns:
        Fully formatted markdown response
    """
    if not courses:
        return "I couldn't find any courses matching your criteria. Please try refining your search."
    
    response = f"{intro_text}\n\n"
    response += "📚 **Recommended Courses:**\n\n"
    
    for idx, course in enumerate(courses, 1):
        course_name = course.get("name", "Unknown Course")
        course_url = course.get("course_url", "#")
        
        # Prepend base URL if provided and URL is relative
        if base_url and not course_url.startswith(("http://", "https://", "#")):
            course_url = f"{base_url.rstrip('/')}/{course_url.lstrip('/')}"
        
        description = course.get("description", "")
        topics = course.get("topics", [])
        
        response += create_course_card_markdown(
            course_name=course_name,
            course_url=course_url,
            description=description,
            topics=topics,
            index=idx
        )
        response += "\n"
    
    response += "\n💡 *Click on any course link above to learn more and enroll!*"
    
    return format_markdown_for_chat(response)


def format_error_message(error_type: str = "general") -> str:
    """
    Generate user-friendly error messages.
    
    Args:
        error_type: Type of error (general, search, network, etc.)
        
    Returns:
        Formatted error message
    """
    error_messages = {
        "general": "I apologize, but I encountered an error. Please try again.",
        "search": "I'm having trouble searching for courses right now. Please try again in a moment.",
        "network": "I'm experiencing connection issues. Please check your connection and try again.",
        "no_results": "I couldn't find any courses matching your query. Could you please rephrase or provide more details?"
    }
    
    return error_messages.get(error_type, error_messages["general"])


def sanitize_markdown_links(text: str) -> str:
    """
    Ensure markdown links are properly formatted.
    
    Args:
        text: Text containing markdown links
        
    Returns:
        Text with sanitized markdown links
    """
    # Fix broken markdown links
    text = re.sub(r'\[([^\]]+)\]\s*\(([^\)]+)\)', r'[\1](\2)', text)
    
    # Ensure URLs in links don't have spaces
    def fix_url(match):
        link_text = match.group(1)
        url = match.group(2).replace(' ', '%20')
        return f'[{link_text}]({url})'
    
    text = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', fix_url, text)
    
    return text


def format_skill_gap_course_card(
    course: Dict[str, Any],
    index: int
) -> str:
    """
    Format a single course card for skill gap recommendations.
    Uses clean, professional formatting with clickable heading links.
    
    Args:
        course: Course dictionary with name, url, description, difficulty
        index: Course number (1-indexed)
        
    Returns:
        Formatted markdown card for one course
    """
    name = course.get("name", course.get("course_name", "Unknown Course"))
    url = course.get("course_url", "#")
    description = course.get("description", course.get("course_description", ""))
    difficulty = course.get("difficulty", course.get("course_difficulty", ""))
    
    # Clean and truncate description to 1-2 lines (120 characters max)
    if description:
        # Remove common metadata prefixes
        lines = description.split('\n')
        clean_lines = []
        for line in lines:
            line = line.strip()
            if not any(line.lower().startswith(prefix) for prefix in [
                'course_difficulty:', 'link:', 'source:', 'description:',
                'skill tags:', '🏫', '📊', '🏷️', '🔗', 'difficulty:'
            ]):
                clean_lines.append(line)
        
        description = ' '.join(clean_lines).strip()
        
        # Limit to 1-2 lines (approximately 120 characters)
        if len(description) > 120:
            description = description[:117] + "..."
    
    # Build card with clickable heading
    card = f"### [{name}]({url})\n\n"
    
    # Add difficulty if available
    if difficulty:
        difficulty = difficulty.strip().title()
        if difficulty.lower() not in name.lower():
            card += f"**Level:** {difficulty}\n\n"
    
    # Add description (1-2 lines only)
    if description:
        card += f"{description}\n\n"
    
    return card


def format_skill_gap_recommendations(
    intro_text: str,
    courses: List[Dict[str, Any]],
    skill_gaps: List[str] = None
) -> str:
    """
    Format course recommendations specifically for skill gap remediation.
    Uses professional, minimalist structure with clickable heading links.
    
    Args:
        intro_text: Brief introduction explaining the recommendations
        courses: List of course dictionaries
        skill_gaps: Optional list of skill gaps being addressed
        
    Returns:
        Fully formatted markdown response for skill gap courses
    """
    if not courses:
        return "I couldn't find any courses matching your skill gaps. Please try a different search."
    
    response = ""
    
    # Add skill gaps section if provided
    if skill_gaps:
        response += "**⚠️ Skill Gaps:**\n"
        for gap in skill_gaps[:5]:  # Limit to top 5
            response += f"• {gap}\n"
        response += "\n"
    
    # Add intro
    if intro_text:
        response += f"{intro_text}\n\n"
    
    # Add courses header
    response += "**📚 Recommended Courses:**\n\n"
    
    # Add each course card
    for idx, course in enumerate(courses, 1):
        response += format_skill_gap_course_card(course, idx)
    
    # Add footer
    response += "---\n\n"
    response += "*💡 Click on any course title above to access the full course details and enroll.*"
    
    return format_markdown_for_chat(response)
