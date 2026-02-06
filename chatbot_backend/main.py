from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
from typing import Dict
from pydantic import BaseModel

from app.core.config import ChatbotConfig
from app.core.graph import get_conversation_graph
from app.models.models import create_initial_state, ConversationState
from app.services.feedback_service import generate_feedback

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Chatbot Service")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=ChatbotConfig.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request models for feedback generation
class GenerateFeedbackRequest(BaseModel):
    question: str
    response: str
    github_url: str = None
    score: float = 0
    max_score: float = 0

# Get the compiled conversation graph
conversation_graph = get_conversation_graph()

# Store conversation state per connection
conversation_states: Dict[int, ConversationState] = {}

@app.websocket("/chat")
async def chat_endpoint(websocket: WebSocket, employee_id: str = None):
    """
    WebSocket endpoint for real-time chat communication.
    Uses LangGraph workflow to process messages.
    
    Query Parameters:
        employee_id: The authenticated user's employee GUID (optional for dev, required for production)
    
    Example: ws://localhost:8000/chat?employee_id=<guid>
    """
    await websocket.accept()
    connection_id = id(websocket)
    
    # Initialize conversation state for this connection
    initial_state = create_initial_state("")
    
    # Add employee_id to metadata if provided (for assessment queries)
    if employee_id:
        initial_state["metadata"]["employee_id"] = employee_id
        logger.info(f"✅ WebSocket connection established [ID: {connection_id}] [Employee: {employee_id[:8]}...]")
    else:
        logger.warning(f"⚠️ WebSocket connection without employee_id [ID: {connection_id}]")
    
    conversation_states[connection_id] = initial_state
    
    try:
        while True:
            # Receive message from client
            user_message = await websocket.receive_text()
            logger.info(f"👤 User [{connection_id}]: {user_message}")
            print(f"👤 User [{connection_id}]: {user_message}")  # Display user request in terminal
            
            try:
                # Get current state for this connection
                current_state = conversation_states[connection_id]
                
                # Update state with new user input
                current_state["user_input"] = user_message
                current_state["should_continue"] = True  # Reset for each turn
                
                # Process through LangGraph workflow
                # The graph will loop internally (preprocessing -> router -> node -> router)
                # until should_continue becomes False (exit command)
                result = conversation_graph.invoke(current_state)
                
                # Update stored state to maintain history across WebSocket messages
                conversation_states[connection_id] = result
                
                # Extract bot reply from metadata
                bot_reply = result["metadata"].get("last_response", "I'm sorry, I couldn't process that.")
                logger.info(f"🤖 Bot [{connection_id}]: {bot_reply}")
                logger.info(f"📊 History length: {len(result.get('history', []))} messages")
                
                # Send reply back to client
                await websocket.send_text(bot_reply)
                
                # Check if conversation should end (user said goodbye/exit)
                # Note: Guardrail blocks don't end conversation, only explicit exit commands
                if not result.get("should_continue", True):
                    logger.info(f"User said goodbye - Ending conversation for connection {connection_id}")
                    await websocket.close()
                    break
                
            except Exception as e:
                error_message = f"Error processing request: {str(e)}"
                logger.error(f"❌ Error [{connection_id}]: {error_message}", exc_info=True)
                await websocket.send_text("Sorry, I encountered an error. Please try again.")
                
    except WebSocketDisconnect:
        logger.info(f"🔌 WebSocket connection closed [ID: {connection_id}]")
    finally:
        # Clean up conversation state
        if connection_id in conversation_states:
            del conversation_states[connection_id]
            logger.info(f"Cleaned up state for connection {connection_id}")

@app.get("/")
async def root():
    return {
        "message": "Chatbot Service is running",
        "websocket_endpoint": "ws://localhost:8000/chat",
        "status": "online"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "chatbot"}

@app.post("/api/v1/generate-feedback")
async def generate_ai_feedback(
    request: GenerateFeedbackRequest
):
    """
    Generate AI feedback and automated score for a submission response.
    
    Request body:
    {
        "question": "The question text",
        "response": "The student's response",
        "github_url": "Optional GitHub link",
        "score": 0,
        "max_score": 10
    }
    
    Response:
    {
        "feedback": "Constructive feedback text",
        "score": 7.5,
        "reasoning": "Brief explanation of the score",
        "message": "Feedback text",
        "success": true
    }
    """
    try:
        # Call the feedback generation service
        result = generate_feedback(
            question=request.question,
            response=request.response,
            score=request.score,
            max_score=request.max_score,
            github_url=request.github_url
        )
        
        return {
            "feedback": result['feedback'],
            "score": result['score'],
            "reasoning": result['reasoning'],
            "message": result['feedback'],
            "success": True
        }
    
    except Exception as e:
        error_msg = f"Error generating feedback: {str(e)}"
        return {
            "feedback": "Unable to generate feedback. Please try again later.",
            "score": 0,
            "reasoning": "Evaluation failed",
            "message": error_msg,
            "success": False,
            "error": str(e)
        }

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("🚀 Starting Chatbot Service with LangGraph")
    logger.info("=" * 60)
    logger.info(f"📍 Server: http://{ChatbotConfig.HOST}:{ChatbotConfig.PORT}")
    logger.info(f"🔌 WebSocket: ws://localhost:{ChatbotConfig.PORT}/chat")
    logger.info(f"🏥 Health Check: http://localhost:{ChatbotConfig.PORT}/health")
    logger.info("=" * 60)
    uvicorn.run(
        app, 
        host=ChatbotConfig.HOST, 
        port=ChatbotConfig.PORT,
        log_level="info"
    )
