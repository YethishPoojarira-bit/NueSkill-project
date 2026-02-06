"""
AI Feedback Generation Service
Handles generation of constructive feedback and automated scoring for student submissions.
"""

import logging
import re
from typing import Optional, Dict, Any
from app.core.config import get_azure_openai_client, AzureOpenAIConfig

logger = logging.getLogger(__name__)


def generate_feedback(
    question: str,
    response: str,
    score: float = 0,
    max_score: float = 0,
    github_url: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generate AI-powered constructive feedback and automated score for a student submission.
    
    Args:
        question: The question text asked to the student
        response: The student's response/answer
        score: Current score given to the submission (0-max_score) - NOT USED for AI generation
        max_score: Maximum possible score for this question
        github_url: Optional GitHub link if the response includes one
        
    Returns:
        Dictionary with:
        {
            "feedback": str - Constructive feedback for the student,
            "score": float - AI-calculated score (0 to max_score),
            "reasoning": str - Brief explanation of the score
        }
        
    Raises:
        Exception: If feedback generation fails
    """
    try:
        client = get_azure_openai_client()
        
        # Prepare context info
        github_info = f"\n\nGitHub Link provided: {github_url}" if github_url else ""
        
        # Check if response is empty or missing
        if not response or response.strip() == "":
            return {
                "score": 0.0,
                "reasoning": "No response provided by the student.",
                "feedback": "You did not provide an answer to this question. Please make sure to submit your response before the deadline."
            }
        
        # Create a comprehensive prompt for both scoring and feedback
        prompt = f"""You are an expert educator and evaluator. You must analyze the student's submission and provide a score and feedback.

**Question (Max Score: {max_score} points):**
{question}

**Student's Response:**
{response}{github_info}

**Your Task:**
1. Carefully evaluate the response based on correctness, completeness, clarity, and depth
2. Assign a numerical score between 0 and {max_score}
3. Provide reasoning for the score
4. Give constructive feedback

**Scoring Guidelines:**
- 0 points: Completely wrong, irrelevant, or no understanding shown
- 1-{max_score//2} points: Partially correct but significant gaps or errors
- {max_score//2+1}-{max_score-1} points: Mostly correct with minor issues
- {max_score} points: Excellent, complete, and accurate

**CRITICAL**: You MUST respond in this EXACT format (no markdown, no code blocks):

SCORE: [write only the number, for example: 4.5]
REASONING: [1-2 sentences explaining the score]
FEEDBACK: [3-5 sentences of constructive feedback]

Example format:
SCORE: 4.5
REASONING: The response demonstrates a solid understanding of the core concepts but lacks specific examples.
FEEDBACK: Your explanation of the main principles is clear and accurate. However, to strengthen your answer, consider adding real-world examples and discussing potential edge cases. Overall, this is a good response that shows you understand the fundamentals.

Now evaluate the student's response above:"""
        
        # Call Azure OpenAI to generate feedback and score
        message = client.chat.completions.create(
            model=AzureOpenAIConfig.DEPLOYMENT,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert educational evaluator. You provide fair, honest evaluations with accurate numerical scores. You ALWAYS follow the exact format requested: SCORE, REASONING, and FEEDBACK on separate lines. Never use markdown formatting or code blocks in your response."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_tokens=AzureOpenAIConfig.MAX_TOKENS,
            top_p=0.9
        )
        
        response_text = message.choices[0].message.content.strip()
        
        # Parse the response
        parsed = _parse_feedback_response(response_text, max_score) 
        return parsed
        
    except Exception as e:
        error_msg = f"Error generating feedback: {str(e)}"
        raise Exception(error_msg)


def _parse_feedback_response(response_text: str, max_score: float) -> Dict[str, Any]:
    """
    Parse the AI response to extract score, reasoning, and feedback.
    
    Expected format:
    SCORE: [number]
    REASONING: [text]
    FEEDBACK: [text]
    
    Args:
        response_text: Raw response from Azure OpenAI
        max_score: Maximum possible score
        
    Returns:
        Dictionary with score, reasoning, and feedback
    """
    try:    
        # Remove any markdown code block formatting if present
        response_text = response_text.replace('```', '').strip()
        
        lines = response_text.split('\n')
        score = None
        reasoning = ""
        feedback = ""
        
        current_section = None
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            logger.info(f"Line {i}: '{line_stripped[:80]}...'")
            
            # Check for SCORE
            if re.match(r'^SCORE:?\s*', line_stripped, re.IGNORECASE):
                try:
                    # Extract everything after "SCORE:"
                    score_part = re.sub(r'^SCORE:?\s*', '', line_stripped, flags=re.IGNORECASE)

                    # Find the first number (integer or decimal)
                    number_match = re.search(r'(\d+\.?\d*)', score_part)
                    if number_match:
                        score_num = float(number_match.group(1))
                        score = min(max(score_num, 0), max_score)
                    else:
                        score = 0.0
                except Exception as e:
                    score = 0.0
                current_section = "score"
                
            # Check for REASONING
            elif re.match(r'^REASONING:?\s*', line_stripped, re.IGNORECASE):
                reasoning_part = re.sub(r'^REASONING:?\s*', '', line_stripped, flags=re.IGNORECASE)
                reasoning = reasoning_part
                current_section = "reasoning"
                
            # Check for FEEDBACK
            elif re.match(r'^FEEDBACK:?\s*', line_stripped, re.IGNORECASE):
                feedback_part = re.sub(r'^FEEDBACK:?\s*', '', line_stripped, flags=re.IGNORECASE)
                feedback = feedback_part
                current_section = "feedback"
                
            # Continue current section
            elif line_stripped:
                if current_section == "reasoning" and not re.match(r'^(SCORE|FEEDBACK):?\s*', line_stripped, re.IGNORECASE):
                    reasoning += " " + line_stripped
                elif current_section == "feedback" and not re.match(r'^(SCORE|REASONING):?\s*', line_stripped, re.IGNORECASE):
                    feedback += " " + line_stripped
        
        # Final check and fallback
        if score is None or score == 0.0:
            # Try to find any number pattern in the response
            score_patterns = [
                r'(?:score|points?)[:\s]+(\d+\.?\d*)',
                r'(\d+\.?\d*)\s*(?:/|out of)\s*\d+',
                r'(\d+\.?\d*)\s*points?',
                r'give.*?(\d+\.?\d*)',
                r'award.*?(\d+\.?\d*)',
            ]
            
            for pattern in score_patterns:
                match = re.search(pattern, response_text, re.IGNORECASE)
                if match:
                    try:
                        found_score = float(match.group(1))
                        if 0 <= found_score <= max_score:
                            score = found_score
                            break
                    except:
                        continue
        
        if score is None:
            score = 0.0
            
        if not feedback:
            feedback = "Your response has been evaluated. Please review the score."
            
        if not reasoning:
            reasoning = "Evaluation completed."
        
        result = {
            "score": float(score),
            "reasoning": reasoning.strip(),
            "feedback": feedback.strip()
        }
        
        return result
        
    except Exception as e:
        return {
            "score": 0.0,
            "reasoning": "Unable to generate reasoning due to parsing error.",
            "feedback": "Unable to generate feedback due to parsing error."
        }