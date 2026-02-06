"""
WebSocket Manager - Handle WebSocket connections for real-time updates
Similar to SignalR implementation in the UI
"""

import socketio
from typing import Dict, Set, Callable
import logging

logger = logging.getLogger(__name__)


class WebSocketManager:
    """
    Manages WebSocket connections for real-time communication with clients
    Similar to SignalR hubs in .NET backend
    """
    
    def __init__(self):
        """Initialize Socket.IO server with CORS support"""
        self.sio = socketio.AsyncServer(
            async_mode='asgi',
            cors_allowed_origins='*',
            logger=True,
            engineio_logger=True,
            ping_timeout=60,
            ping_interval=25
        )
        
        # Track connected clients by employee_id
        self.connected_clients: Dict[str, Set[str]] = {}  # {employee_id: {sid1, sid2, ...}}
        
        # Register event handlers
        self._register_handlers()
    
    def _register_handlers(self):
        """Register Socket.IO event handlers"""
        
        @self.sio.event
        async def connect(sid, environ, auth=None):
            """Handle client connection"""
            try:
                logger.info(f"Client connected: {sid}")
                
                # Extract employee_id from query parameters
                query_string = environ.get('QUERY_STRING', '')
                employee_id = None
                
                logger.info(f"Query string: {query_string}")
                
                if query_string:
                    params = dict(param.split('=') for param in query_string.split('&') if '=' in param)
                    employee_id = params.get('employeeId')
                
                if employee_id:
                    # Track this connection
                    if employee_id not in self.connected_clients:
                        self.connected_clients[employee_id] = set()
                    self.connected_clients[employee_id].add(sid)
                    
                    # Save employee_id in session
                    await self.sio.save_session(sid, {'employee_id': employee_id})
                    logger.info(f"Client {sid} registered for employee: {employee_id}")
                else:
                    logger.warning(f"Client {sid} connected without employee_id")
                
                return True
            except Exception as e:
                logger.error(f"Error in connect handler: {e}")
                return False
        
        @self.sio.event
        async def disconnect(sid):
            """Handle client disconnection"""
            logger.info(f"Client disconnected: {sid}")
            
            # Get employee_id from session
            session = await self.sio.get_session(sid)
            employee_id = session.get('employee_id')
            
            if employee_id and employee_id in self.connected_clients:
                self.connected_clients[employee_id].discard(sid)
                if not self.connected_clients[employee_id]:
                    del self.connected_clients[employee_id]
                logger.info(f"Client {sid} removed from employee: {employee_id}")
        
        @self.sio.event
        async def ping(sid, data):
            """Handle ping from client"""
            return {"status": "pong", "timestamp": data.get("timestamp")}
    
    async def emit_to_employee(self, employee_id: str, event: str, data: dict):
        """
        Emit event to all connections of a specific employee
        Similar to SignalR's SendAsync to specific user
        
        Args:
            employee_id: The employee ID to send to
            event: Event name (e.g., 'ReportAnalysisUpdate', 'CourseRecommendation')
            data: Data to send
        """
        if employee_id in self.connected_clients:
            for sid in self.connected_clients[employee_id]:
                await self.sio.emit(event, data, room=sid)
                logger.info(f"Emitted '{event}' to employee {employee_id} (sid: {sid})")
        else:
            logger.warning(f"No connected clients for employee: {employee_id}")
    
    async def emit_progress(self, employee_id: str, workflow_id: str, step: str, status: str, message: str, data: dict = None):
        """
        Emit workflow progress update to employee
        
        Args:
            employee_id: The employee ID
            workflow_id: Unique workflow execution ID
            step: Current step name (e.g., 'routing', 'report_analysis', 'course_recommendation')
            status: Status ('started', 'in_progress', 'completed', 'error')
            message: Human-readable message
            data: Additional data
        """
        payload = {
            "workflowId": workflow_id,
            "step": step,
            "status": status,
            "message": message,
            "timestamp": self._get_timestamp(),
            "data": data or {}
        }
        
        await self.emit_to_employee(employee_id, "WorkflowProgress", payload)
    
    async def emit_report_analysis(self, employee_id: str, workflow_id: str, analysis_result: dict):
        """
        Emit report analysis results
        
        Args:
            employee_id: The employee ID
            workflow_id: Workflow execution ID
            analysis_result: Analysis results from consultant agent
        """
        payload = {
            "workflowId": workflow_id,
            "type": "report_analysis",
            "result": analysis_result,
            "timestamp": self._get_timestamp()
        }
        
        await self.emit_to_employee(employee_id, "ReportAnalysisComplete", payload)
    
    async def emit_course_recommendation(self, employee_id: str, workflow_id: str, recommendation_result: dict):
        """
        Emit course recommendation results
        
        Args:
            employee_id: The employee ID
            workflow_id: Workflow execution ID
            recommendation_result: Course recommendation from consultant agent
        """
        payload = {
            "workflowId": workflow_id,
            "type": "course_recommendation",
            "result": recommendation_result,
            "timestamp": self._get_timestamp()
        }
        
        await self.emit_to_employee(employee_id, "CourseRecommendationComplete", payload)
    
    async def broadcast(self, event: str, data: dict):
        """
        Broadcast event to all connected clients
        
        Args:
            event: Event name
            data: Data to broadcast
        """
        await self.sio.emit(event, data)
        logger.info(f"Broadcasted '{event}' to all clients")
    
    def _get_timestamp(self) -> str:
        """Get current timestamp in ISO format"""
        from datetime import datetime
        return datetime.utcnow().isoformat() + "Z"
    
    def get_asgi_app(self):
        """Get ASGI app for mounting to FastAPI"""
        return socketio.ASGIApp(self.sio)


# Global instance
websocket_manager = WebSocketManager()
