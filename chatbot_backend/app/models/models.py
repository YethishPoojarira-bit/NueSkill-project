"""
State models for LangGraph chatbot workflow.
Defines the conversation state schema and management.
"""
from typing import List, Dict, Any
from typing_extensions import TypedDict


class ConversationState(TypedDict):
    """
    State schema for the conversation graph.
    
    Attributes:
        messages: List of conversation messages (user and assistant)
        user_input: Current user input message
        should_continue: Flag to determine if conversation should continue
        metadata: Additional metadata for the conversation
        history: Multi-turn chat history as list of {role, content} dicts (persists across turns)
    """
    messages: List[Dict[str, str]]
    user_input: str
    should_continue: bool
    metadata: Dict[str, Any]
    history: List[Dict[str, str]]


def create_initial_state(user_message: str) -> ConversationState:
    """
    Create initial conversation state with system prompt.
    
    Args:
        user_message: The user's initial message
        
    Returns:
        ConversationState with system prompt and user message
    """
    return ConversationState(
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant for an online learning portal. "
                          "Be friendly, concise, and educational. Help users with their "
                          "questions about courses, assignments, and learning materials."
            }
        ],
        user_input=user_message,
        should_continue=True,
        metadata={},
        history=[]
    )
