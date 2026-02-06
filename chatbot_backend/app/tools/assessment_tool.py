"""
Assessment results tool for fetching and analyzing student submissions.
Handles API calls to the backend to retrieve grading summaries.
"""
import os
import httpx
import logging
import asyncio
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class AssessmentTool:
    """
    Tool for fetching assessment results from the backend API.
    Retrieves grading summaries including scores, feedback, and question details.
    """
    
    def __init__(self):
        """Initialize the assessment tool with API configuration."""
        self.base_url = os.getenv("BACKEND_API_URL")
        if not self.base_url:
            raise ValueError(
                "BACKEND_API_URL environment variable is required. "
                "Please set it in your .env file (e.g., BACKEND_API_URL=https://your-backend.azurewebsites.net)"
            )
        self.api_timeout = int(os.getenv("API_TIMEOUT", "30"))
        # Skip SSL verification for local HTTPS with self-signed certificates
        # For production, set VERIFY_SSL=true in environment
        self.verify_ssl = os.getenv("VERIFY_SSL", "false").lower() == "true"
        if not self.verify_ssl:
            logger.warning("⚠️ SSL verification disabled for API calls (development mode)")
    
    async def get_user_submissions(
        self, 
        employee_id: str,
        limit: int = 10
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Fetch list of submissions for a user.
        
        Args:
            employee_id: The GUID of the employee/user
            limit: Maximum number of submissions to return (default 10)
            
        Returns:
            List of submission summaries or None if error
        """
        try:
            url = f"{self.base_url}/api/v1/assignment/submissions"
            params = {"employeeId": employee_id}
            
            logger.info(f"🔍 Fetching submissions for employee: {employee_id}")
            
            async with httpx.AsyncClient(timeout=self.api_timeout, verify=self.verify_ssl) as client:
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    # Filter only graded submissions (status = 3)
                    graded_submissions = [sub for sub in data if sub.get('status') == 3]
                    # Limit to specified number, prioritize most recent
                    submissions = sorted(
                        graded_submissions, 
                        key=lambda x: x.get('submittedAt', ''), 
                        reverse=True
                    )[:limit]
                    logger.info(f"✅ Found {len(submissions)} graded submissions")
                    return submissions
                elif response.status_code == 404:
                    logger.warning(f"⚠️ No submissions found for employee: {employee_id}")
                    return []
                else:
                    logger.error(f"❌ API error: {response.status_code} - {response.text}")
                    return None
                    
        except httpx.TimeoutException:
            logger.error(f"⏱️ Timeout fetching submissions for: {employee_id}")
            return None
        except httpx.ConnectError as e:
            logger.error(f"❌ Cannot connect to backend API at {self.base_url}: {str(e)}")
            logger.error("💡 Make sure the backend API is running (dotnet run)")
            return None
        except Exception as e:
            logger.error(f"❌ Error fetching submissions: {str(e)}", exc_info=True)
            return None
    
    async def get_assessment_results(
        self, 
        submission_id: str, 
        employee_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Fetch detailed assessment results from the backend API.
        
        Args:
            submission_id: The GUID of the submission
            employee_id: The GUID of the employee/user
            
        Returns:
            Dictionary containing assessment results or None if not found
        """
        try:
            url = f"{self.base_url}/api/v1/grade/summary/{submission_id}"
            params = {"employeeId": employee_id}
            
            logger.info(f"🔍 Fetching assessment results for submission: {submission_id}")
            
            async with httpx.AsyncClient(timeout=self.api_timeout, verify=self.verify_ssl) as client:
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"✅ Successfully fetched assessment results for: {data.get('assignmentTitle', 'Unknown')}")
                    return data
                elif response.status_code == 404:
                    logger.warning(f"⚠️ No assessment found for submission: {submission_id}")
                    return None
                else:
                    logger.error(f"❌ API error: {response.status_code} - {response.text}")
                    return None
                    
        except httpx.TimeoutException:
            logger.error(f"⏱️ Timeout fetching assessment results for: {submission_id}")
            return None
        except httpx.ConnectError as e:
            logger.error(f"❌ Cannot connect to backend API at {self.base_url}: {str(e)}")
            logger.error("💡 Make sure the backend API is running (dotnet run)")
            return None
        except Exception as e:
            logger.error(f"❌ Error fetching assessment results: {str(e)}", exc_info=True)
            return None
    
    def parse_assessment_results(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse and structure assessment results for LLM consumption.
        
        Args:
            data: Raw assessment data from API
            
        Returns:
            Structured assessment summary
        """
        try:
            question_reviews = data.get("questionReviews", [])
            
            # Calculate overall statistics
            total_questions = len(question_reviews)
            correct_answers = sum(1 for q in question_reviews if q.get("isCorrect", False))
            total_marks_obtained = sum(q.get("marksObtained", 0) or 0 for q in question_reviews)
            total_max_marks = sum(q.get("maxScore", 0) or 0 for q in question_reviews)
            
            percentage = (total_marks_obtained / total_max_marks * 100) if total_max_marks > 0 else 0
            
            # Categorize questions
            strengths = []
            gaps = []
            
            for question in question_reviews:
                question_summary = {
                    "question_text": question.get("questionText", ""),
                    "question_type": question.get("questionType", ""),
                    "marks_obtained": question.get("marksObtained", 0),
                    "max_score": question.get("maxScore", 0),
                    "is_correct": question.get("isCorrect", False),
                    "feedback": question.get("feedback", ""),
                    "selected_answer": question.get("selectedAnswer", ""),
                }
                
                if question.get("isCorrect", False):
                    strengths.append(question_summary)
                else:
                    gaps.append(question_summary)
            
            return {
                "assignment_title": data.get("assignmentTitle", "Unknown Assignment"),
                "employee_name": data.get("employeeName", "Unknown"),
                "submission_id": data.get("submissionId", ""),
                "employee_id": data.get("employeeId", ""),
                "overall_stats": {
                    "total_questions": total_questions,
                    "correct_answers": correct_answers,
                    "incorrect_answers": total_questions - correct_answers,
                    "total_marks_obtained": round(total_marks_obtained, 2),
                    "total_max_marks": round(total_max_marks, 2),
                    "percentage": round(percentage, 2),
                    "grade": self._calculate_grade(percentage)
                },
                "strengths": strengths,
                "gaps": gaps
            }
            
        except Exception as e:
            logger.error(f"Error parsing assessment results: {str(e)}", exc_info=True)
            return {}
    
    def _calculate_grade(self, percentage: float) -> str:
        """
        Calculate letter grade based on percentage score.
        
        Args:
            percentage: Score percentage (0-100)
            
        Returns:
            Letter grade (A, B, C, D, F)
        """
        if percentage >= 90:
            return "A"
        elif percentage >= 80:
            return "B"
        elif percentage >= 70:
            return "C"
        elif percentage >= 60:
            return "D"
        else:
            return "F"
    
    def get_user_submissions_sync(
        self, 
        employee_id: str,
        limit: int = 10
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Synchronous version of get_user_submissions for use in sync contexts.
        """
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # We're in an async context, create a new thread to run the async function
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, self.get_user_submissions(employee_id, limit))
                    return future.result()
            else:
                return asyncio.run(self.get_user_submissions(employee_id, limit))
        except RuntimeError:
            # No event loop, create one
            return asyncio.run(self.get_user_submissions(employee_id, limit))
    
    def get_assessment_results_sync(
        self, 
        submission_id: str, 
        employee_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Synchronous version of get_assessment_results for use in sync contexts.
        """
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # We're in an async context, create a new thread to run the async function
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(asyncio.run, self.get_assessment_results(submission_id, employee_id))
                    return future.result()
            else:
                return asyncio.run(self.get_assessment_results(submission_id, employee_id))
        except RuntimeError:
            # No event loop, create one
            return asyncio.run(self.get_assessment_results(submission_id, employee_id))
    
    def format_assessment_summary(self, parsed_data: Dict[str, Any]) -> str:
        """
        Format assessment results as a concise, human-readable text summary.
        
        Args:
            parsed_data: Parsed assessment data
            
        Returns:
            Formatted text summary
        """
        if not parsed_data:
            return ""
        
        summary_parts = []
        
        # Header
        summary_parts.append(f"**Assessment: {parsed_data['assignment_title']}**")
        summary_parts.append(f"Student: {parsed_data['employee_name']}")
        
        # Overall Performance
        stats = parsed_data["overall_stats"]
        summary_parts.append(f"\n📊 Overall Performance:")
        summary_parts.append(f"Score: {stats['total_marks_obtained']}/{stats['total_max_marks']} ({stats['percentage']}%)")
        summary_parts.append(f"Grade: {stats['grade']}")
        summary_parts.append(f"Correct: {stats['correct_answers']}/{stats['total_questions']} questions")
        
        # Strengths
        if parsed_data["strengths"]:
            summary_parts.append(f"\n✅ Strengths ({len(parsed_data['strengths'])} questions):")
            for idx, strength in enumerate(parsed_data["strengths"][:3], 1):  # Show top 3
                summary_parts.append(f"{idx}. {strength['question_text'][:60]}{'...' if len(strength['question_text']) > 60 else ''}")
        
        # Areas for Improvement
        if parsed_data["gaps"]:
            summary_parts.append(f"\n⚠️ Areas for Improvement ({len(parsed_data['gaps'])} questions):")
            for idx, gap in enumerate(parsed_data["gaps"][:3], 1):  # Show top 3
                summary_parts.append(f"{idx}. {gap['question_text'][:60]}{'...' if len(gap['question_text']) > 60 else ''}")
        
        return "\n".join(summary_parts)


def format_submissions_list(submissions: List[Dict[str, Any]]) -> str:
    """
    Format submission list for user selection with clickable action buttons.
    Uses special markup: [ASSESSMENT_BUTTON:index:title]
    
    Args:
        submissions: List of submission dictionaries
        
    Returns:
        Formatted string with clickable assessment buttons
    """
    if not submissions:
        return "📭 No graded assessments found."
    
    lines = ["📚 **Your Graded Assessments:**\n"]
    
    for idx, sub in enumerate(submissions, 1):
        title = sub.get('title', 'Untitled')
        sub_type = sub.get('type', 'Assignment')
        submitted_at = sub.get('submittedAt', '')[:10]  # Date only
        
        # Add clickable button with special markup
        lines.append(
            f"[ASSESSMENT_BUTTON:{idx}:{title}]\n"
            f"   📋 {sub_type} | 📅 {submitted_at}\n"
        )
    
    lines.append("\n💬 **Click on any assessment above** to see detailed analysis.")
    
    return "\n".join(lines)


def get_assessment_tool() -> AssessmentTool:
    """Factory function to create AssessmentTool instance."""
    return AssessmentTool()
