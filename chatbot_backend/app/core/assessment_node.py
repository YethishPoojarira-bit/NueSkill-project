"""
Assessment results node for handling user queries about their assessment performance.
Uses AssessmentTool to fetch results and LLM to provide natural language explanations.
"""
from typing import Dict, Optional, Tuple
from langsmith import traceable
from app.models.models import ConversationState
from app.core.config import get_azure_openai_client, AzureOpenAIConfig
from app.tools.assessment_tool import get_assessment_tool, format_submissions_list
from app.utils.memory import get_memory_manager
from app.core.config import ChatbotConfig
import logging
import re
import asyncio

logger = logging.getLogger(__name__)

# Initialize assessment tool
assessment_tool = get_assessment_tool()

# Initialize memory manager
memory_manager = get_memory_manager(
    max_messages=ChatbotConfig.MAX_HISTORY_LENGTH,
    max_tokens=4000
)


def extract_employee_id_from_state(state: ConversationState) -> Optional[str]:
    """
    Extract employee ID from state metadata or user context.
    In production, this should come from authenticated user session.
    
    Args:
        state: Current conversation state
        
    Returns:
        Employee ID string or None
    """
    # Try to get from state metadata (should be set during authentication)
    employee_id = state.get("metadata", {}).get("employee_id")
    
    if employee_id:
        return employee_id
    
    # TODO: In production, get from authenticated session
    logger.warning("⚠️ Employee ID not found in state.")
    
    # For development: Use test employee ID from environment
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    test_employee_id = os.getenv("TEST_EMPLOYEE_ID")
    if test_employee_id:
        logger.warning(f"⚠️ Using TEST_EMPLOYEE_ID from .env for development: {test_employee_id[:8]}...")
        return test_employee_id
    
    # Try to extract from recent conversation
    recent_context = "\n".join([msg.get("content", "") for msg in state.get("history", [])[-5:]])
    guid_pattern = r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
    guids = re.findall(guid_pattern, recent_context)
    
    # Look for employee ID pattern
    if guids:
        logger.info(f"📝 Extracted employee ID from conversation: {guids[0][:8]}...")
        return guids[0]  # Return first GUID found
    
    logger.error("❌ No employee ID found anywhere (state, env, or conversation)")
    return None


def extract_submission_selection(user_query: str, submissions_list: list = None) -> Optional[str]:
    """
    Extract submission selection from user query.
    Handles formats like: "assessment #2", "show results for #3", or direct submission ID.
    
    Args:
        user_query: User's question
        submissions_list: List of previously shown submissions
        
    Returns:
        Submission ID string or None
    """
    # Pattern 1: Assessment number reference (e.g., "#2", "number 3", "assessment 1")
    number_pattern = r'(?:#|number|assessment)\s*(\d+)'
    match = re.search(number_pattern, user_query, re.IGNORECASE)
    
    if match and submissions_list:
        index = int(match.group(1)) - 1  # Convert to 0-based index
        if 0 <= index < len(submissions_list):
            return submissions_list[index].get('submissionId')
    
    # Pattern 2: Direct GUID mention
    guid_pattern = r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
    guids = re.findall(guid_pattern, user_query)
    
    if guids:
        return guids[0]  # Return first GUID found
    
    return None


def is_requesting_list(user_query: str) -> bool:
    """
    Determine if user is requesting a list of assessments vs specific results.
    
    Args:
        user_query: User's question
        
    Returns:
        True if requesting list, False if requesting specific results
    """
    list_keywords = [
        'show my assessments',
        'list my assessments',
        'my assessments',
        'what assessments',
        'which assessments',
        'show all',
        'list all',
        'my submissions',
        'assessment list'
    ]
    
    user_query_lower = user_query.lower()
    
    # Check if explicitly requesting a list
    if any(keyword in user_query_lower for keyword in list_keywords):
        return True
    
    # Check if selecting specific assessment (has number or ID)
    if re.search(r'#\d+|assessment \d+|results for|details for', user_query_lower):
        return False
    
    # Default: if no submission ID found, assume requesting list
    guid_pattern = r'[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}'
    has_guid = bool(re.search(guid_pattern, user_query))
    
    return not has_guid


@traceable(name="assessment_results_node")
async def assessment_results_node(state: ConversationState) -> ConversationState:
    """
    Assessment results node that handles queries about assessment performance.
    
    This node handles two scenarios:
    1. List assessments: User asks "show my assessments" → Display list of up to 10 assessments
    2. Analyze assessment: User selects specific assessment → Detailed analysis with LLM explanation
    
    Args:
        state: Current conversation state
        
    Returns:
        Updated state with assessment list or detailed analysis
    """
    try:
        user_query = state["user_input"]
        
        logger.info("=" * 80)
        logger.info(f"📊 ASSESSMENT RESULTS NODE TRIGGERED")
        logger.info(f"📝 Query: '{user_query}'")
        
        # Add user message to history with buffer management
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
        logger.info("=" * 80)
        
        # Get employee ID from state (should come from authentication)
        employee_id = extract_employee_id_from_state(state)
        
        if not employee_id:
            logger.error("❌ No employee ID found in state")
            
            auth_error_message = (
                "I'm sorry, but I couldn't identify your employee account. "
                "Please make sure you're logged in to view your assessment results. "
                "\n\nIf you continue to have issues, please contact support."
            )
            
            state["history"] = memory_manager.add_message(
                state["history"],
                role="assistant",
                content=auth_error_message
            )
            
            state["messages"].append({"role": "user", "content": user_query})
            state["messages"].append({"role": "assistant", "content": auth_error_message})
            state["metadata"]["last_response"] = auth_error_message
            state["metadata"]["assessment_status"] = "no_employee_id"
            
            logger.info("=" * 80)
            return state
        
        # Determine if user wants list or specific results
        requesting_list = is_requesting_list(user_query)
        
        if requesting_list:
            logger.info("📋 User requesting list of assessments")
            return await _handle_assessment_list(state, employee_id, user_query)
        else:
            logger.info("🔍 User requesting specific assessment analysis")
            return await _handle_specific_assessment(state, employee_id, user_query)
        
    except Exception as e:
        logger.error(f"Assessment Results Node: Error - {str(e)}", exc_info=True)
        
        error_message = (
            "I apologize, but I encountered an error while processing your request. "
            "Please try again in a moment, or contact support if the issue persists."
        )
        
        state["history"] = memory_manager.add_message(
            state["history"],
            role="assistant",
            content=error_message
        )
        
        state["messages"].append({"role": "assistant", "content": error_message})
        state["metadata"]["last_response"] = error_message
        state["metadata"]["error"] = str(e)
        state["metadata"]["assessment_status"] = "error"
        
        return state


async def _handle_assessment_list(
    state: ConversationState,
    employee_id: str,
    user_query: str
) -> ConversationState:
    """
    Handle request to list user's assessments.
    Fetches up to 10 most recent submissions.
    """
    try:
        logger.info(f"📋 Fetching submission list for employee: {employee_id[:8]}...")
        
        # Fetch submissions
        submissions = await assessment_tool.get_user_submissions(
            employee_id=employee_id,
            limit=10
        )
        
        if submissions is None:
            error_message = (
                "I'm sorry, but I couldn't connect to the assessment system at this time. "
                "This might be because the backend API is not running. "
                "\n\n💡 If you're a developer, please start the backend API first:\n"
                "`cd online_learning_backend && dotnet run`"
            )
            
            state["history"] = memory_manager.add_message(
                state["history"],
                role="assistant",
                content=error_message
            )
            
            state["messages"].append({"role": "user", "content": user_query})
            state["messages"].append({"role": "assistant", "content": error_message})
            state["metadata"]["last_response"] = error_message
            state["metadata"]["assessment_status"] = "list_error"
            
            return state
        
        if not submissions:
            no_assessments_message = (
                "📭 You don't have any assessed assignments yet. "
                "\n\nOnce your instructor grades your submissions, "
                "they'll appear here and you can ask me to explain your results!"
            )
            
            state["history"] = memory_manager.add_message(
                state["history"],
                role="assistant",
                content=no_assessments_message
            )
            
            state["messages"].append({"role": "user", "content": user_query})
            state["messages"].append({"role": "assistant", "content": no_assessments_message})
            state["metadata"]["last_response"] = no_assessments_message
            state["metadata"]["assessment_status"] = "no_assessments"
            
            logger.info("📭 No assessments found for user")
            logger.info("=" * 80)
            return state
        
        # Format submissions list
        formatted_list = format_submissions_list(submissions)
        
        # Store submissions in metadata for follow-up queries
        state["metadata"]["cached_submissions"] = submissions
        state["metadata"]["assessment_status"] = "list_shown"
        
        state["history"] = memory_manager.add_message(
            state["history"],
            role="assistant",
            content=formatted_list
        )
        
        state["messages"].append({"role": "user", "content": user_query})
        state["messages"].append({"role": "assistant", "content": formatted_list})
        state["metadata"]["last_response"] = formatted_list
        
        logger.info(f"✅ Displayed {len(submissions)} assessments to user")
        logger.info("=" * 80)
        
        return state
        
    except Exception as e:
        logger.error(f"Error handling assessment list: {str(e)}", exc_info=True)
        raise


async def _handle_specific_assessment(
    state: ConversationState,
    employee_id: str,
    user_query: str
) -> ConversationState:
    """
    Handle request for specific assessment analysis.
    Fetches detailed results and generates LLM explanation.
    """
    try:
        # Try to extract submission ID from query
        cached_submissions = state.get("metadata", {}).get("cached_submissions", [])
        submission_id = extract_submission_selection(user_query, cached_submissions)
        
        if not submission_id:
            logger.warning("⚠️ No submission ID found in query")
            
            help_message = (
                "I'd be happy to show you detailed assessment results! "
                "\n\nPlease either:\n"
                "1. Say \"show my assessments\" to see your assessment list, then select one\n"
                "2. Provide the submission ID directly\n\n"
                "Example: \"Show results for assessment #2\" or \"Show results for submission <id>\""
            )
            
            state["history"] = memory_manager.add_message(
                state["history"],
                role="assistant",
                content=help_message
            )
            
            state["messages"].append({"role": "user", "content": user_query})
            state["messages"].append({"role": "assistant", "content": help_message})
            state["metadata"]["last_response"] = help_message
            state["metadata"]["assessment_status"] = "no_submission_id"
            
            logger.info("=" * 80)
            return state
        
        logger.info(f"🔍 Fetching results for submission: {submission_id[:8]}...")
        
        # Fetch assessment results asynchronously
        assessment_data = await assessment_tool.get_assessment_results(
            submission_id=submission_id,
            employee_id=employee_id
        )
        
        if not assessment_data:
            logger.warning("⚠️ No assessment data found")
            
            not_found_message = (
                f"I couldn't find assessment results for the provided IDs. "
                f"Please check:\n"
                f"- The submission ID is correct\n"
                f"- The employee ID matches your account\n"
                f"- The assignment has been graded\n\n"
                f"If you continue to have issues, please contact your instructor."
            )
            
            state["history"] = memory_manager.add_message(
                state["history"],
                role="assistant",
                content=not_found_message
            )
            
            state["messages"].append({"role": "user", "content": user_query})
            state["messages"].append({"role": "assistant", "content": not_found_message})
            state["metadata"]["last_response"] = not_found_message
            state["metadata"]["assessment_status"] = "not_found"
            
            logger.info("=" * 80)
            return state
        
        # Parse assessment results
        parsed_results = assessment_tool.parse_assessment_results(assessment_data)
        formatted_summary = assessment_tool.format_assessment_summary(parsed_results)
        
        logger.info(f"✅ Assessment parsed: {parsed_results['assignment_title']}")
        logger.info(f"📊 Score: {parsed_results['overall_stats']['percentage']}%")
        
        # Build enhanced prompt for LLM - focused on scores, strengths, and gaps only
        system_message = """You are a concise educational assistant helping students understand their assessment results.

Your task:
- Provide ONLY scores, strengths, and gaps in bullet-point format
- Keep explanations short and accurate
- Use bold formatting for section headers: **📊 Scores**, **✅ Strengths**, **⚠️ Gaps**
- Each bullet point should be one clear sentence
- Cite specific question topics when relevant
- Enable follow-up questions by being precise

Do NOT include:
- Long paragraphs or narratives
- General recommendations
- Motivational messages
- Redundant information"""

        user_prompt = f"""Assessment: {parsed_results['assignment_title']}

Data:
- Score: {parsed_results['overall_stats']['total_marks_obtained']}/{parsed_results['overall_stats']['total_max_marks']} ({parsed_results['overall_stats']['percentage']}%)
- Grade: {parsed_results['overall_stats']['grade']}
- Correct: {parsed_results['overall_stats']['correct_answers']}/{parsed_results['overall_stats']['total_questions']} questions

Strengths (Correct):
{_format_question_list(parsed_results['strengths'])}

Gaps (Incorrect):
{_format_question_list(parsed_results['gaps'])}

Provide a concise analysis in this exact format:

**📊 Scores**
• [Score summary in one line]

**✅ Strengths**
• [List 2-3 specific strengths with question topics]

**⚠️ Gaps**
• [List 2-3 specific gaps with question topics]

Keep it short, accurate, and enable follow-up questions."""

        # Call LLM for natural language explanation
        client = get_azure_openai_client()
        
        response = client.chat.completions.create(
            model=AzureOpenAIConfig.MODEL,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,  # Lower temperature for more focused, accurate responses
            max_tokens=400  # Reduced for concise bullet points
        )
        
        llm_explanation = response.choices[0].message.content.strip()
        logger.info(f"📝 Generated explanation: {llm_explanation[:100]}...")
        
        # Add clickable button for course recommendations based on gaps
        if parsed_results.get('gaps'):
            llm_explanation += "\n\n[COURSE_BUTTON:Recommend Courses for My Skill Gaps]"
        
        # Add assistant response to history
        state["history"] = memory_manager.add_message(
            state["history"],
            role="assistant",
            content=llm_explanation
        )
        
        # Maintain backward compatibility
        state["messages"].append({"role": "user", "content": user_query})
        state["messages"].append({"role": "assistant", "content": llm_explanation})
        
        # Store metadata
        buffer_info = memory_manager.get_buffer_info(state["history"])
        state["metadata"]["last_response"] = llm_explanation
        state["metadata"]["assessment_data"] = parsed_results
        state["metadata"]["assessment_status"] = "success"
        state["metadata"]["tokens_used"] = response.usage.total_tokens if response.usage else 0
        state["metadata"]["history_length"] = buffer_info["message_count"]
        state["metadata"]["buffer_utilization"] = buffer_info["buffer_utilization"]
        
        logger.info(
            f"✅ Assessment Results Complete | "
            f"Tokens: {state['metadata']['tokens_used']} | "
            f"History: {buffer_info['message_count']}/{memory_manager.max_messages} msgs"
        )
        logger.info("=" * 80)
        
        return state
        
    except Exception as e:
        logger.error(f"Error handling specific assessment: {str(e)}", exc_info=True)
        raise


def _format_question_list(questions: list) -> str:
    """Helper to format question list for LLM prompt."""
    if not questions:
        return "None"
    
    formatted = []
    for idx, q in enumerate(questions[:5], 1):  # Limit to top 5
        formatted.append(
            f"{idx}. {q['question_text']} "
            f"(Score: {q['marks_obtained']}/{q['max_score']})"
        )
        if q.get('feedback'):
            formatted.append(f"   Feedback: {q['feedback']}")
    
    return "\n".join(formatted)


# Synchronous wrapper for the async node
@traceable(name="assessment_results_node_sync")
def assessment_results_node_sync(state: ConversationState) -> ConversationState:
    """
    Synchronous wrapper for assessment_results_node.
    Uses existing event loop if available, otherwise creates new one.
    """
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    # Run the async function in the current event loop
    if loop.is_running():
        # Event loop already running - schedule as a coroutine
        import concurrent.futures
        import threading
        
        result_container = {}
        exception_container = {}
        
        def run_in_thread():
            try:
                new_loop = asyncio.new_event_loop()
                asyncio.set_event_loop(new_loop)
                result = new_loop.run_until_complete(assessment_results_node(state))
                result_container['result'] = result
                new_loop.close()
            except Exception as e:
                exception_container['exception'] = e
        
        thread = threading.Thread(target=run_in_thread)
        thread.start()
        thread.join()
        
        if 'exception' in exception_container:
            raise exception_container['exception']
        
        return result_container['result']
    else:
        # No running loop - safe to run directly
        return loop.run_until_complete(assessment_results_node(state))
