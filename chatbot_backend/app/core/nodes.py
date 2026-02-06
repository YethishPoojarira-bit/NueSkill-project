"""
LangGraph nodes for the chatbot workflow.
Contains router, LLM, and other processing nodes.
"""
from typing import Dict, Any, Literal
from langsmith import traceable
from app.models.models import ConversationState
from app.core.config import get_azure_openai_client, AzureOpenAIConfig, ChatbotConfig
from app.services.rag_service import get_rag_service
from app.utils.response_formatter import (
    format_course_recommendations,
    format_skill_gap_recommendations, 
    format_error_message, 
    sanitize_markdown_links
)
from app.utils.memory import get_memory_manager
import logging
import json
import re

logger = logging.getLogger(__name__)

# Initialize conversational buffer memory manager
memory_manager = get_memory_manager(
    max_messages=ChatbotConfig.MAX_HISTORY_LENGTH,
    max_tokens=4000  # Approximate token limit to prevent context overflow
)


@traceable(name="router_node")
def router_node(state: ConversationState) -> ConversationState:
    """
    Intelligent router with context-aware clarification and intent detection.
    
    Routes to:
    - Course recommendation queries → course_recommendation_node (RAG)
    - Assessment queries → assessment_results_node
    - General chat queries → llm_node
    - Exit phrases → end
    - Clarification needed → end (after asking question)
    
    Args:
        state: Current conversation state
        
    Returns:
        Updated state with routing decision
    """
    user_input = state.get("user_input", "").strip()
    user_input_lower = user_input.lower()
    
    # Get conversation history for context
    recent_history = memory_manager.get_context_window(state["history"], window_size=8)
    history_context = "\n".join([f"{msg['role']}: {msg['content'][:150]}" for msg in recent_history])
    
    # Check for exit conditions first
    exit_phrases = ["exit", "quit", "bye", "goodbye", "end chat"]
    if user_input_lower in exit_phrases:
        logger.info(f"Router: Detected exit phrase '{user_input}'")
        
        # Add user message to history
        state["history"].append({
            "role": "user",
            "content": user_input
        })
        
        # Add farewell message
        farewell_message = "Thank you for using our learning portal! If you have any more questions in the future, feel free to reach out. Goodbye! 👋"
        state["history"].append({
            "role": "assistant",
            "content": farewell_message
        })
        
        # Maintain backward compatibility
        state["messages"].append({"role": "user", "content": user_input})
        state["messages"].append({"role": "assistant", "content": farewell_message})
        state["metadata"]["last_response"] = farewell_message
        state["metadata"]["history_length"] = len(state["history"])
        
        state["should_continue"] = False
        state["metadata"]["route_decision"] = "end"
        return state
    
    # Check for empty input
    if not user_input:
        logger.warning("Router: Empty user input detected")
        
        # Add error message for empty input
        error_message = "Please enter a message to continue our conversation."
        state["history"].append({
            "role": "assistant",
            "content": error_message
        })
        state["messages"].append({"role": "assistant", "content": error_message})
        state["metadata"]["last_response"] = error_message
        state["metadata"]["history_length"] = len(state["history"])
        
        state["should_continue"] = False
        state["metadata"]["route_decision"] = "end"
        return state
    
    # Fast-path for assessment number references (e.g., "#4", "assessment 2")
    # This ensures reliable routing when users select from assessment list
    assessment_number_pattern = r'(?:#|number|assessment)\s*\d+|^#?\d+$|show.*#\d+|results.*#\d+'
    if re.search(assessment_number_pattern, user_input_lower):
        logger.info(f"🚀 Fast-path: Detected assessment number reference → assessment_results")
        state["metadata"]["route_decision"] = "assessment_results"
        return state
    
    try:
        # Use LLM for intelligent routing with context awareness
        client = get_azure_openai_client()
        
        classification_prompt = f"""You are an intelligent router for a learning portal chatbot. Analyze the query with conversation context.

Recent conversation:
{history_context}

Current query: "{user_input}"

Your task:
1. Determine the user's intent
2. Check if you have enough information to proceed
3. Extract any missing information from conversation history if available

Intents:
- "assessment_results": Query to LIST assessments OR SELECT specific assessment by number/ID
- "course_recommendation": Query about courses/learning materials/recommendations  
- "general_chat": Greetings, questions ABOUT results content (strengths/gaps/why), other topics

Context-aware rules:
- "list my assessments" / "show my assessments" → assessment_results (LIST)
- "show results for #X" / "assessment #X" / "#X" (any number reference) → assessment_results (SELECTION)
- "show details for X" / "tell me about assessment X" → assessment_results (SELECTION)
- User references number after seeing assessment list → assessment_results (SELECTION)
- "what are my strengths/gaps/weaknesses" (after showing DETAILED results) → general_chat
- "why did I get X wrong" (after showing DETAILED results) → general_chat
- "recommend courses based on gaps" → course_recommendation
- "recommend me Python courses" → course_recommendation

CRITICAL: ANY query with "#<number>" or "assessment <number>" after an assessment list → route to "assessment_results"
IMPORTANT: Only route to general_chat if user is discussing/analyzing DETAILED results already shown, NOT when selecting from a list

Respond with JSON:
{{"intent": "<intent>", "needs_clarification": true/false, "extracted_info": "<any info from context>", "clarifying_question": "<question if needed>"}}

Examples:
Query: "list my assessments" → {{"intent": "assessment_results", "needs_clarification": false, "extracted_info": "user wants to see list of all assessments"}}

Query: "Show results for #4" → {{"intent": "assessment_results", "needs_clarification": false, "extracted_info": "user selecting assessment number 4"}}

Query: "#7" (after assessment list shown) → {{"intent": "assessment_results", "needs_clarification": false, "extracted_info": "user selecting assessment 7 from list"}}

Query: "show details for the second one" (after list) → {{"intent": "assessment_results", "needs_clarification": false, "extracted_info": "selecting second assessment"}}

History: [Assistant showed DETAILED results with "✅ Strengths: Strong in variables" and "⚠️ Gaps: Weak in loops"]
Query: "what are my strengths" → {{"intent": "general_chat", "needs_clarification": false, "extracted_info": "discussing detailed results already shown"}}

History: [Assistant showed DETAILED assessment analysis]
Query: "why did I get question 3 wrong" → {{"intent": "general_chat", "needs_clarification": false, "extracted_info": "asking about specific question from detailed results"}}

Query: "suggest me courses based on my weakness" → {{"intent": "course_recommendation", "needs_clarification": false, "extracted_info": "course recommendation based on gaps"}}

JSON:"""

        response = client.chat.completions.create(
            model=AzureOpenAIConfig.MODEL,
            messages=[
                {"role": "system", "content": "You are an intelligent router that understands context. Respond ONLY with valid JSON."},
                {"role": "user", "content": classification_prompt}
            ],
            temperature=0.1,
            max_tokens=300
        )
        
        classification_text = response.choices[0].message.content.strip()
        logger.debug(f"Router LLM response: {classification_text}")
        
        # Parse JSON response
        try:
            # Extract JSON if wrapped in markdown code blocks
            if "```json" in classification_text:
                classification_text = classification_text.split("```json")[1].split("```")[0].strip()
            elif "```" in classification_text:
                classification_text = classification_text.split("```")[1].split("```")[0].strip()
            
            classification = json.loads(classification_text)
            intent = classification.get("intent", "general_chat")
            needs_clarification = classification.get("needs_clarification", False)
            extracted_info = classification.get("extracted_info", "")
            clarifying_question = classification.get("clarifying_question", "")
            
        except json.JSONDecodeError as e:
            logger.warning(f"Router: Failed to parse LLM response as JSON: {e}. Defaulting to general_chat")
            intent = "general_chat"
            needs_clarification = False
            extracted_info = ""
            clarifying_question = ""
        
        # Handle clarification if needed (skip for course recommendations)
        if needs_clarification and clarifying_question and intent != "course_recommendation":
            logger.info(f"🤔 Clarification needed for intent '{intent}'")
            
            # Add user message to history
            state["history"] = memory_manager.add_message(
                state["history"],
                role="user",
                content=user_input
            )
            
            # Add clarifying question to history
            state["history"] = memory_manager.add_message(
                state["history"],
                role="assistant",
                content=clarifying_question
            )
            
            # Backward compatibility
            state["messages"].append({"role": "user", "content": user_input})
            state["messages"].append({"role": "assistant", "content": clarifying_question})
            
            state["metadata"]["last_response"] = clarifying_question
            state["metadata"]["clarification_requested"] = True
            state["metadata"]["route_decision"] = "end"
            
            logger.info(f"❓ Asked clarification: {clarifying_question[:80]}...")
            return state
        
        # Store extracted context info
        if extracted_info:
            state["metadata"]["extracted_context"] = extracted_info
            logger.info(f"📝 Extracted from context: {extracted_info}")
        
        # Route based on intent
        if intent == "course_recommendation":
            logger.info(f"Router: Routing to COURSE_RECOMMENDATION")
            state["metadata"]["route_decision"] = "course_recommendation"
        elif intent == "assessment_results":
            logger.info(f"Router: Routing to ASSESSMENT_RESULTS")
            state["metadata"]["route_decision"] = "assessment_results"
        else:
            logger.info(f"Router: Routing to GENERAL_CHAT")
            state["metadata"]["route_decision"] = "general_chat"
        
        state["metadata"]["routing_method"] = "context_aware_llm"
        state["metadata"]["clarification_requested"] = False
        state["should_continue"] = True
        
    except Exception as e:
        logger.error(f"Router: Error in LLM classification - {str(e)}. Defaulting to general_chat")
        state["metadata"]["route_decision"] = "general_chat"
        state["metadata"]["routing_method"] = "error_fallback"
        state["metadata"]["routing_error"] = str(e)
        state["should_continue"] = True
    
    return state


@traceable(name="llm_node")
def llm_node(state: ConversationState) -> ConversationState:
    """
    LLM node that processes user input and generates AI response with multi-turn memory.
    
    This node:
    - Appends current user message to history
    - Calls Azure OpenAI with full history context
    - Appends assistant response to history
    - Maintains conversation memory across turns
    - Instructs LLM NOT to recommend courses (use course_recommendation_node instead)
    
    Args:
        state: Current conversation state
        
    Returns:
        Updated state with LLM response and updated history
    """
    try:
        user_message = state["user_input"]
        
        # Add user message to history with buffer memory management
        state["history"] = memory_manager.add_message(
            state["history"], 
            role="user", 
            content=user_message
        )
        
        # Log buffer info
        buffer_info = memory_manager.get_buffer_info(state["history"])
        logger.info(
            f"LLM Node: Processing message | "
            f"History: {buffer_info['message_count']} msgs | "
            f"Tokens: ~{buffer_info['estimated_tokens']} | "
            f"Buffer: {buffer_info['buffer_utilization']:.1%}"
        )
        
        # Get Azure OpenAI client
        client = get_azure_openai_client()
        
        # Prepare system message with clear instructions
        system_message = {
            "role": "system",
            "content": """You are a friendly AI assistant for an online learning portal chatbot. 

Your ONLY purpose is to help users with:
- Learning and education topics
- Questions about how the portal works
- General assistance with online learning
- Greetings and polite conversation
- Answering follow-up questions using conversation context

Guidelines:
- Use conversation history to understand context and follow-up questions
- For greetings (hi, hello, hey): Respond warmly and briefly, ask how you can help with learning
- For learning-related questions: Provide concise, helpful answers (2-3 sentences max)
- For thanks/acknowledgments: Respond politely and offer further assistance
- For IRRELEVANT questions (booking flights, cooking recipes, sports, weather, etc.): 
  Politely decline and redirect: "I'm here to help with learning and courses on our online portal. I can't assist with [topic]. Is there anything about online learning I can help you with?"
- DO NOT recommend or mention specific courses - that's handled separately
- Keep responses conversational and to-the-point

Remember: Stay focused on education and learning. Reject anything unrelated to the online learning portal."""
        }
        
        # Build messages with system message first, then full history
        messages_with_system = [system_message] + state["history"]
        
        # Call Azure OpenAI with conversation history
        response = client.chat.completions.create(
            model=AzureOpenAIConfig.MODEL,
            messages=messages_with_system,
            temperature=AzureOpenAIConfig.TEMPERATURE,
            max_tokens=AzureOpenAIConfig.MAX_TOKENS
        )
        
        # Extract assistant response
        assistant_message = response.choices[0].message.content
        
        # Add assistant response to history with buffer memory management
        state["history"] = memory_manager.add_message(
            state["history"],
            role="assistant",
            content=assistant_message
        )
        
        # Also maintain backward compatibility with messages field
        state["messages"].append({"role": "user", "content": user_message})
        state["messages"].append({"role": "assistant", "content": assistant_message})
        
        # Store last response and buffer info in metadata
        buffer_info = memory_manager.get_buffer_info(state["history"])
        state["metadata"]["last_response"] = assistant_message
        state["metadata"]["tokens_used"] = response.usage.total_tokens if response.usage else 0
        state["metadata"]["history_length"] = buffer_info["message_count"]
        state["metadata"]["buffer_utilization"] = buffer_info["buffer_utilization"]
        state["metadata"]["estimated_tokens"] = buffer_info["estimated_tokens"]
        
        logger.info(
            f"LLM Node: Response generated | "
            f"Tokens used: {state['metadata']['tokens_used']} | "
            f"History: {buffer_info['message_count']}/{memory_manager.max_messages} msgs | "
            f"Buffer: {buffer_info['buffer_utilization']:.1%}"
        )
        
        return state
        
    except Exception as e:
        logger.error(f"LLM Node: Error processing request - {str(e)}")
        
        # Add error message to conversation with buffer management
        error_message = "I apologize, but I encountered an error processing your request. Please try again."
        state["history"] = memory_manager.add_message(
            state["history"],
            role="assistant",
            content=error_message
        )
        state["messages"].append({"role": "assistant", "content": error_message})
        state["metadata"]["last_response"] = error_message
        state["metadata"]["error"] = str(e)
        
        return state


def route_based_on_intent(state: ConversationState) -> Literal["course_recommendation", "assessment_results", "llm_node", "end"]:
    """
    Conditional edge function to route based on LLM intent classification.
    
    Args:
        state: Current conversation state
        
    Returns:
        Next node name: "course_recommendation", "assessment_results", "llm_node", or "end"
    """
    if not state.get("should_continue", True):
        return "end"
    
    route_decision = state["metadata"].get("route_decision", "general_chat")
    
    if route_decision == "course_recommendation":
        return "course_recommendation"
    elif route_decision == "assessment_results":
        return "assessment_results"
    elif route_decision == "general_chat":
        return "llm_node"
    else:
        return "end"


@traceable(name="course_recommendation_node")
def course_recommendation_node(state: ConversationState) -> ConversationState:
    """
    Course recommendation node using RAG with Azure AI Search and multi-turn memory.
    
    This node:
    - Uses history context to understand follow-up questions
    - Performs semantic search on Azure AI Search
    - Formats results with clickable links
    - Maintains conversation memory across turns
    
    Args:
        state: Current conversation state
        
    Returns:
        Updated state with formatted course recommendations and updated history
    """
    try:
        user_query = state["user_input"]
        
        logger.info("="*80)
        logger.info(f"🎓 COURSE RECOMMENDATION NODE TRIGGERED")
        logger.info(f"📝 Query: '{user_query}'")
        
        # Add user message to history with buffer memory management
        state["history"] = memory_manager.add_message(
            state["history"],
            role="user",
            content=user_query
        )
        
        buffer_info = memory_manager.get_buffer_info(state["history"])
        logger.info(
            f"📜 History: {buffer_info['message_count']} msgs | "
            f"Tokens: ~{buffer_info['estimated_tokens']} | "
            f"Buffer: {buffer_info['buffer_utilization']:.1%}"
        )
        
        # Extract course topic from conversation history if current query is vague
        search_query = user_query
        if len(user_query.split()) < 3 or user_query.lower() in ["anything is fine", "whatever", "any", "fine"]:
            # Look for course topics in recent history
            for msg in reversed(state["history"][:-1]):  # Exclude current message
                if msg["role"] == "user":
                    content = msg["content"].lower()
                    # Look for programming languages/frameworks
                    topics = []
                    for topic in [".net", "dotnet", "c#", "python", "javascript", "react", "angular", "data engineering", "machine learning", "ai"]:
                        if topic in content:
                            topics.append(topic)
                    if topics:
                        search_query = " ".join(topics)
                        logger.info(f"📝 Extracted topic from history: '{search_query}'")
                        break
        
        logger.info(f"🔍 Using search query: '{search_query}'")
        logger.info("="*80)
        rag_service = get_rag_service()
        logger.info("✅ RAG Service initialized")
        
        # Check if user is asking for study plan/recommendations based on weaknesses/gaps
        search_query = user_query
        gaps_found = []
        clean_topics = []
        is_skill_gap_request = False
        is_roadmap_request = False
        num_courses = 3  # Default
        
        # Detect specific topic requests (e.g., "recommend courses on angular")
        specific_topics = ['angular', 'react', 'vue', 'python', 'java', 'c#', '.net', 'javascript', 
                          'typescript', 'node', 'django', 'flask', 'spring', 'sql', 'mongodb',
                          'aws', 'azure', 'kubernetes', 'docker', 'machine learning', 'data science']
        
        has_specific_topic = any(topic in user_query.lower() for topic in specific_topics)
        
        # Check for roadmap/study plan requests (show 5 courses)
        roadmap_keywords = ['roadmap', 'study plan', 'complete', 'learning path', 'course plan']
        if any(keyword in user_query.lower() for keyword in roadmap_keywords) and has_specific_topic:
            is_roadmap_request = True
            num_courses = 5
            logger.info(f"📚 Roadmap request detected for topic in query")
        
        # Only use skill gap logic if no specific topic is mentioned
        elif not has_specific_topic and any(keyword in user_query.lower() for keyword in ['weakness', 'gap', 'skill gap', 'improve', 'based on my']):
            is_skill_gap_request = True
            # Extract gaps from recent conversation history (buffer memory)
            import re
            
            # Look through recent assistant messages for gap/weakness information
            recent_history = state["history"][-10:]  # Last 10 messages
            
            for msg in reversed(recent_history):  # Search backwards from most recent
                if msg.get("role") == "assistant":
                    content = msg.get("content", "")
                    
                    # Look for "⚠️ Gaps" section in assessment results
                    if "⚠️ Gaps" in content or "Gaps" in content:
                        # Extract topics after "⚠️ Gaps" or bullet points
                        gaps_section = content.split("⚠️ Gaps")[-1] if "⚠️ Gaps" in content else content.split("Gaps")[-1]
                        
                        # Extract bullet points or topics (look for lines with • or -)
                        gap_lines = re.findall(r'[•\-]\s*([^\n]+)', gaps_section)
                        
                        # Also extract topics in parentheses like "(Question 1)"
                        gap_topics = re.findall(r'([A-Za-z\s]+)(?:\s*\(Question|\s*-)', gaps_section)
                        
                        gaps_found.extend(gap_lines)
                        gaps_found.extend(gap_topics)
                        
                        if gaps_found:
                            logger.info(f"📋 Found {len(gaps_found)} gaps in conversation history")
                            break
            
            # If gaps found, build enhanced search query
            if gaps_found:
                # Clean and deduplicate topics
                for topic in gaps_found[:7]:  # Use top 7 gaps
                    # Remove common words and clean
                    cleaned = re.sub(r'\(.*?\)', '', topic)  # Remove parentheses
                    cleaned = cleaned.strip().lower()
                    if len(cleaned) > 3 and cleaned not in clean_topics:
                        clean_topics.append(cleaned)
                
                # Build targeted search query
                topics_str = " ".join(clean_topics)
                search_query = f"{topics_str} fundamentals tutorial course"
                logger.info(f"🎯 Enhanced search query from conversation gaps: {search_query[:150]}...")
            else:
                logger.info("ℹ️ No gaps found in recent history, using original query")
                is_skill_gap_request = False
        else:
            logger.info(f"📌 Direct topic request: '{user_query}' - Using original query")
        
        # Retrieve course recommendations using RAG
        logger.info(f"🔍 Performing semantic search on Azure AI Search (top_k={num_courses})...")
        rag_results = rag_service.get_course_recommendations(search_query, top_k=num_courses)
        
        context = rag_results["context"]
        recommended_courses = rag_results["recommended_courses"]
        
        logger.info(f"✅ RAG Search Complete: Found {len(recommended_courses)} unique courses")
        logger.info(f"📊 Total search results: {rag_results['total_results']}")
        
        if recommended_courses:
            logger.info("📚 Courses found:")
            for idx, course in enumerate(recommended_courses, 1):
                logger.info(f"   {idx}. {course.get('name', 'Unknown')} (score: {course.get('relevance_score', 0):.2f})")
        
        if not recommended_courses:
            logger.warning("⚠️ No courses found in Azure AI Search for this query")
            no_results_message = ("I couldn't find any courses matching your query in our database. "
                                "Could you please rephrase or try a different topic?")
            
            # Add to history with buffer management
            state["history"] = memory_manager.add_message(
                state["history"],
                role="assistant",
                content=no_results_message
            )
            
            # Maintain backward compatibility
            state["messages"].append({"role": "user", "content": user_query})
            state["messages"].append({"role": "assistant", "content": no_results_message})
            
            buffer_info = memory_manager.get_buffer_info(state["history"])
            state["metadata"]["last_response"] = no_results_message
            state["metadata"]["course_count"] = 0
            state["metadata"]["history_length"] = buffer_info["message_count"]
            state["metadata"]["buffer_utilization"] = buffer_info["buffer_utilization"]
            logger.info("="*80)
            return state
        
        # Build enhanced prompt with RAG context and conversation history
        if is_roadmap_request:
            system_message = """You are a helpful course advisor.
For roadmap/study plan requests: Write a brief 1-2 sentence intro explaining the learning path.
Focus on progression and comprehensive coverage."""
        else:
            system_message = """You are a helpful course advisor.
Create a very brief intro (1 sentence max) or skip it entirely if not needed.
Focus only on course recommendations."""

        # Build context-aware prompt using recent conversation window
        conversation_context = ""
        if len(state["history"]) > 1:
            # Use memory manager to get optimal context window (excludes current message)
            context_window = memory_manager.get_context_window(
                state["history"][:-1],  # Exclude current user message
                window_size=6
            )
            
            # Format non-system messages for context
            recent_exchanges = [m for m in context_window if m.get("role") != "system"]
            if recent_exchanges:
                conversation_context = "\n\nRecent conversation:\n"
                for msg in recent_exchanges:
                    role_label = "User" if msg["role"] == "user" else "Assistant"
                    content_preview = msg['content'][:100] + ("..." if len(msg['content']) > 100 else "")
                    conversation_context += f"{role_label}: {content_preview}\n"

        user_prompt = f"""User asked: "{user_query}"{conversation_context}

Course info: {context[:500]}...

Write a brief intro (1-2 sentences) why these courses are relevant. Focus on benefits."""

        # Call LLM for introduction text with conversation context
        client = get_azure_openai_client()
        
        response = client.chat.completions.create(
            model=AzureOpenAIConfig.MODEL,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_prompt}
            ],
            temperature=AzureOpenAIConfig.TEMPERATURE,
            max_tokens=100
        )
        
        intro_text = response.choices[0].message.content.strip()
        if len(intro_text) < 20:  # Skip very short intros
            intro_text = ""
        logger.info(f"📝 Generated intro: {intro_text[:100]}...")
        
        # Build formatted response with clickable links using formatter utility
        logger.info("🎨 Formatting response with markdown and clickable links...")
        
        # Use appropriate formatter based on request type
        if is_skill_gap_request and clean_topics:
            logger.info("📋 Using skill gap course formatter (with gaps section)")
            formatted_response = format_skill_gap_recommendations(
                intro_text=intro_text,
                courses=recommended_courses,
                skill_gaps=clean_topics
            )
        else:
            # For roadmap and general course requests - standard formatter without gaps
            logger.info(f"📋 Using standard course formatter ({num_courses} courses)")
            formatted_response = format_course_recommendations(
                intro_text=intro_text,
                courses=recommended_courses,
                base_url=""  # Add your portal base URL if needed
            )
        
        # Sanitize markdown links to ensure they're properly formatted
        formatted_response = sanitize_markdown_links(formatted_response)
        
        logger.info("✅ Formatted response ready:")
        logger.info(f"   Length: {len(formatted_response)} characters")
        logger.info(f"   Contains {len(recommended_courses)} course cards with links")
        
        # Add assistant response to history with buffer management
        state["history"] = memory_manager.add_message(
            state["history"],
            role="assistant",
            content=formatted_response
        )
        
        # Maintain backward compatibility with messages field
        state["messages"].append({"role": "user", "content": user_query})
        state["messages"].append({"role": "assistant", "content": formatted_response})
        
        # Store metadata with buffer info
        buffer_info = memory_manager.get_buffer_info(state["history"])
        state["metadata"]["last_response"] = formatted_response
        state["metadata"]["recommended_courses"] = recommended_courses
        state["metadata"]["rag_results_count"] = rag_results["total_results"]
        state["metadata"]["tokens_used"] = response.usage.total_tokens if response.usage else 0
        state["metadata"]["course_count"] = len(recommended_courses)
        state["metadata"]["history_length"] = buffer_info["message_count"]
        state["metadata"]["buffer_utilization"] = buffer_info["buffer_utilization"]
        state["metadata"]["estimated_tokens"] = buffer_info["estimated_tokens"]
        
        logger.info(
            f"✅ Course Recommendation Complete | "
            f"Tokens: {state['metadata']['tokens_used']} | "
            f"History: {buffer_info['message_count']}/{memory_manager.max_messages} msgs | "
            f"Buffer: {buffer_info['buffer_utilization']:.1%}"
        )
        logger.info("="*80)
        
        return state
        
    except Exception as e:
        logger.error(f"Course Recommendation Node: Error - {str(e)}", exc_info=True)
        
        # Fallback error message using formatter
        error_message = format_error_message("search")
        
        # Add to history with buffer management
        state["history"] = memory_manager.add_message(
            state["history"],
            role="assistant",
            content=error_message
        )
        
        # Maintain backward compatibility
        state["messages"].append({
            "role": "assistant",
            "content": error_message
        })
        
        buffer_info = memory_manager.get_buffer_info(state["history"])
        state["metadata"]["last_response"] = error_message
        state["metadata"]["error"] = str(e)
        state["metadata"]["history_length"] = buffer_info["message_count"]
        state["metadata"]["buffer_utilization"] = buffer_info["buffer_utilization"]
        
        return state





# Query Type Detection Functions
# Assessment detection functions moved to assessment_node.py


# Handler Functions
# Assessment functions moved to assessment_node.py


# Helper Functions
# Assessment functions moved to assessment_node.py


# Utility Functions
# Assessment functions moved to assessment_node.py


@traceable(name="preprocessing_node")
def preprocessing_node(state: ConversationState) -> ConversationState:
    """
    Optional preprocessing node for input sanitization and validation.
    Can be extended for:
    - Input sanitization
    - Profanity filtering
    - Rate limiting checks
    - Context enrichment
    
    Args:
        state: Current conversation state
        
    Returns:
        Updated state with preprocessed input
    """
    user_input = state.get("user_input", "")
    
    # Trim whitespace
    user_input = user_input.strip()
    
    # Log preprocessing
    logger.debug(f"Preprocessing: Input length = {len(user_input)}")
    
    # Update state
    state["user_input"] = user_input
    state["metadata"]["preprocessing_done"] = True
    
    return state

