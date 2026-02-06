"""
Conversational Buffer Memory wrapper using LangChain's ConversationBufferMemory.
Provides integration with LangGraph workflow and message history management.
"""
from typing import List, Dict, Any, Optional
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import logging

logger = logging.getLogger(__name__)


class LangGraphMemoryAdapter:
    """
    Adapter for LangChain's ConversationBufferMemory to work with LangGraph state.
    
    Features:
    - Integrates LangChain ConversationBufferMemory with LangGraph
    - Manages conversation history with configurable buffer size
    - Provides buffer info and statistics
    - Handles message truncation to prevent token overflow
    """
    
    def __init__(
        self, 
        max_messages: int = 20,
        max_tokens: Optional[int] = None,
        preserve_system_message: bool = True
    ):
        """
        Initialize memory adapter with LangChain's ConversationBufferMemory.
        
        Args:
            max_messages: Maximum number of messages to keep in buffer
            max_tokens: Optional maximum token count
            preserve_system_message: Whether to always keep system messages
        """
        self.max_messages = max_messages
        self.max_tokens = max_tokens
        self.preserve_system_message = preserve_system_message
        
        # Initialize LangChain ChatMessageHistory
        self.memory = ChatMessageHistory()
    
    def add_message(
        self, 
        history: List[Dict[str, str]], 
        role: str, 
        content: str
    ) -> List[Dict[str, str]]:
        """
        Add a message to history and apply buffer memory management.
        
        Args:
            history: Current conversation history
            role: Message role ('user', 'assistant', 'system')
            content: Message content
            
        Returns:
            Updated history with buffer management applied
        """
        # Add new message
        history.append({"role": role, "content": content})
        
        # Save to LangChain memory
        if role == "user":
            self.memory.add_user_message(content)
        elif role == "assistant":
            self.memory.add_ai_message(content)
        
        # Apply buffer management
        return self.apply_buffer(history)
    
    def apply_buffer(self, history: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Apply buffer memory constraints to history.
        
        Keeps:
        - System messages (if preserve_system_message=True)
        - Most recent N messages (where N = max_messages)
        
        Args:
            history: Full conversation history
            
        Returns:
            Trimmed history respecting buffer constraints
        """
        if not history:
            return history
        
        # Separate system messages if we want to preserve them
        system_messages = []
        non_system_messages = []
        
        if self.preserve_system_message:
            for msg in history:
                if msg.get("role") == "system":
                    system_messages.append(msg)
                else:
                    non_system_messages.append(msg)
        else:
            non_system_messages = history
        
        # Apply message count limit
        if len(non_system_messages) > self.max_messages:
            # Keep only the most recent max_messages
            removed_count = len(non_system_messages) - self.max_messages
            non_system_messages = non_system_messages[-self.max_messages:]
            logger.info(
                f"🗑️ Buffer: Trimmed history to {self.max_messages} messages "
                f"(removed {removed_count} old messages)"
            )
        
        # Combine system messages + buffered messages
        buffered_history = system_messages + non_system_messages
        
        # Optional: Apply token limit (approximate)
        if self.max_tokens:
            buffered_history = self._apply_token_limit(buffered_history)
        
        return buffered_history
    
    def _apply_token_limit(self, history: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Apply token limit by removing oldest messages (approximate token counting).
        
        Args:
            history: Current history
            
        Returns:
            History trimmed to fit within token limit
        """
        # Approximate token count (rough estimate: 1 token ≈ 4 characters)
        def estimate_tokens(text: str) -> int:
            return len(text) // 4
        
        total_tokens = sum(estimate_tokens(msg.get("content", "")) for msg in history)
        
        if total_tokens <= self.max_tokens:
            return history
        
        # Separate system messages
        system_msgs = [msg for msg in history if msg.get("role") == "system"]
        other_msgs = [msg for msg in history if msg.get("role") != "system"]
        
        # Calculate system message tokens
        system_tokens = sum(estimate_tokens(msg.get("content", "")) for msg in system_msgs)
        available_tokens = self.max_tokens - system_tokens
        
        # Keep most recent messages within token limit
        trimmed_msgs = []
        current_tokens = 0
        
        for msg in reversed(other_msgs):
            msg_tokens = estimate_tokens(msg.get("content", ""))
            if current_tokens + msg_tokens <= available_tokens:
                trimmed_msgs.insert(0, msg)
                current_tokens += msg_tokens
            else:
                break
        
        logger.info(
            f"🗑️ Buffer: Token limit applied - kept {len(trimmed_msgs)}/{len(other_msgs)} messages "
            f"(~{current_tokens} tokens)"
        )
        
        return system_msgs + trimmed_msgs
    
    def get_buffer_info(self, history: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Get information about current buffer state.
        
        Args:
            history: Current history
            
        Returns:
            Dictionary with buffer statistics
        """
        def estimate_tokens(text: str) -> int:
            return len(text) // 4
        
        total_tokens = sum(estimate_tokens(msg.get("content", "")) for msg in history)
        
        return {
            "message_count": len(history),
            "max_messages": self.max_messages,
            "estimated_tokens": total_tokens,
            "max_tokens": self.max_tokens,
            "buffer_utilization": len(history) / self.max_messages if self.max_messages > 0 else 0,
            "system_messages": len([m for m in history if m.get("role") == "system"]),
            "user_messages": len([m for m in history if m.get("role") == "user"]),
            "assistant_messages": len([m for m in history if m.get("role") == "assistant"])
        }
    
    def clear_buffer(self) -> None:
        """Clear the LangChain memory buffer."""
        self.memory.clear()
        logger.info("🧹 Buffer cleared")
    
    def get_context_window(
        self, 
        history: List[Dict[str, str]], 
        window_size: int = 6
    ) -> List[Dict[str, str]]:
        """
        Get a smaller context window from the history (useful for specific operations).
        
        Args:
            history: Full conversation history
            window_size: Number of recent messages to return
            
        Returns:
            Last N messages from history
        """
        if len(history) <= window_size:
            return history
        
        # Preserve system messages + recent window
        system_msgs = [msg for msg in history if msg.get("role") == "system"]
        non_system = [msg for msg in history if msg.get("role") != "system"]
        
        return system_msgs + non_system[-window_size:]
    
    def load_from_langchain(self) -> List[Dict[str, str]]:
        """
        Load conversation history from LangChain memory.
        
        Returns:
            List of message dictionaries
        """
        messages = self.memory.chat_memory.messages
        history = []
        
        for msg in messages:
            if isinstance(msg, HumanMessage):
                history.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                history.append({"role": "assistant", "content": msg.content})
            elif isinstance(msg, SystemMessage):
                history.append({"role": "system", "content": msg.content})
        
        return history


def get_memory_manager(
    max_messages: int = 20,
    max_tokens: Optional[int] = None
) -> LangGraphMemoryAdapter:
    """
    Factory function to create a memory manager with LangChain ConversationBufferMemory.
    
    Args:
        max_messages: Maximum number of messages in buffer
        max_tokens: Optional token limit
        
    Returns:
        Configured LangGraphMemoryAdapter instance
    """
    return LangGraphMemoryAdapter(
        max_messages=max_messages,
        max_tokens=max_tokens,
        preserve_system_message=True
    )
