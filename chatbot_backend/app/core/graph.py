"""
LangGraph workflow builder.
Defines and compiles the conversation graph with intelligent routing.
"""
from langgraph.graph import StateGraph, END
from app.models.models import ConversationState
from app.core.nodes import (
    router_node, 
    llm_node, 
    course_recommendation_node,
    route_based_on_intent, 
    preprocessing_node
)
from app.core.assessment_node import assessment_results_node_sync
from app.core.guardrail_node import guardrail_node, route_after_guardrail
import logging

logger = logging.getLogger(__name__)


def create_conversation_graph():
    """
    Create and compile the LangGraph conversation workflow with RAG support and multi-turn memory.
    
    Workflow:
    1. preprocessing_node: Sanitize and validate input
    2. guardrail_node: Validate intent and block irrelevant/unsafe messages (NEW)
    3. router_node: Context-aware LLM routing with intelligent clarification handling
    4. Conditional routing:
       - course_recommendation_node: For course-related queries (uses RAG)
       - assessment_results_node: For assessment/grade queries (fetches from backend API)
       - llm_node: For general chat queries
       - END: For exit commands, clarifications, blocked messages, or after response
    5. END: After each response (multi-turn maintained via WebSocket state persistence)
    
    Multi-turn features:
    - Maintains conversation history in state["history"] across WebSocket messages
    - Each user message triggers a fresh graph invocation
    - History persists in WebSocket connection state
    - Follow-up questions use full conversation context from history
    - Router extracts missing information from context before asking clarification
    
    Guardrail features (NEW):
    - Positioned between preprocessing and router
    - Uses separate LLM call to validate user intent
    - Blocks off-topic, irrelevant, or unsafe messages
    - Allows only education/learning-related queries through
    - Context-aware: considers conversation history
    - Provides polite rejection messages for blocked content
    
    Returns:
        Compiled LangGraph workflow
    """
    # Initialize the graph with state schema
    workflow = StateGraph(ConversationState)
    
    # Add nodes
    workflow.add_node("preprocessing", preprocessing_node)
    workflow.add_node("guardrail", guardrail_node)  # NEW: Guardrail node
    workflow.add_node("router", router_node)
    workflow.add_node("llm_node", llm_node)
    workflow.add_node("course_recommendation", course_recommendation_node)
    workflow.add_node("assessment_results", assessment_results_node_sync)
    
    # Define the workflow edges
    # Start -> Preprocessing -> Guardrail -> Router (or END if blocked)
    workflow.set_entry_point("preprocessing")
    workflow.add_edge("preprocessing", "guardrail")
    
    # Guardrail -> Router (if allowed) or END (if blocked)
    workflow.add_conditional_edges(
        "guardrail",
        route_after_guardrail,
        {
            "router": "router",
            "end": END
        }
    )
    
    # Router -> Course Recommendation, Assessment Results, General Chat LLM, or END (conditional based on intent)
    workflow.add_conditional_edges(
        "router",
        route_based_on_intent,
        {
            "course_recommendation": "course_recommendation",
            "assessment_results": "assessment_results",
            "llm_node": "llm_node",
            "end": END
        }
    )
    
    # All processing nodes go to END after generating response
    # Multi-turn memory is maintained via state persistence in WebSocket handler
    workflow.add_edge("llm_node", END)
    workflow.add_edge("course_recommendation", END)
    workflow.add_edge("assessment_results", END)
    
    # Compile the graph
    app = workflow.compile()
    
    logger.info("Conversation graph compiled successfully with guardrails, context-aware routing, and RAG-enabled course recommendations")
    
    return app


# Create a singleton instance of the graph
conversation_graph = create_conversation_graph()


def get_conversation_graph():
    """
    Get the compiled conversation graph.
    
    Returns:
        Compiled LangGraph workflow
    """
    return conversation_graph
