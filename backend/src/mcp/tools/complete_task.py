"""MCP tool for completing tasks via the AI agent."""
import json
from typing import Dict, Any
from mcp.types import Tool
import logging

# Import the existing task service from the Phase II implementation
from app.services.task_service import TaskService


async def complete_task_tool(task_service: TaskService) -> Tool:
    """Create the complete_task MCP tool.
    
    Args:
        task_service: Instance of the task service to use for operations
        
    Returns:
        Configured MCP Tool for completing tasks
    """
    async def handler(params: Dict[str, Any]) -> Dict[str, Any]:
        """Handler for the complete_task tool.
        
        Expected params:
        - task_id: int - The ID of the task to complete
        - user_id: str - The ID of the user who owns the task
        """
        try:
            # Extract parameters
            task_id = params.get("task_id")
            user_id = params.get("user_id")
            
            # Validate required parameters
            if not task_id:
                return {
                    "error": {
                        "type": "invalid_arguments",
                        "message": "Missing required parameter: task_id"
                    }
                }
                
            if not user_id:
                return {
                    "error": {
                        "type": "invalid_arguments",
                        "message": "Missing required parameter: user_id"
                    }
                }
            
            # Attempt to complete the task using the service
            from app.models.task import TaskUpdate
            task_update = TaskUpdate(completed=True)
            db_task = await TaskService.update_task(
                db=None,  # We'll need to get the db session differently
                user_id=user_id,
                task_id=task_id,
                task_update=task_update
            )
            
            if not db_task:
                return {
                    "error": {
                        "type": "invalid_arguments",
                        "message": f"No task found with ID {task_id} for user {user_id}"
                    }
                }
            
            # Return success response
            return {
                "content": [{
                    "type": "text",
                    "text": f"Successfully marked task '{db_task.title}' as completed"
                }],
                "result": {
                    "success": True,
                    "task_id": db_task.id,
                    "task_title": db_task.title,
                    "completed": db_task.completed
                }
            }
            
        except Exception as e:
            logging.error(f"Error in complete_task tool: {str(e)}")
            return {
                "error": {
                    "type": "internal_error",
                    "message": f"Failed to complete task: {str(e)}"
                }
            }
    
    # Define the tool
    tool = Tool(
        name="complete_task",
        description="Mark a task as completed",
        input_schema={
            "type": "object",
            "properties": {
                "task_id": {"type": "integer", "description": "The ID of the task to complete"},
                "user_id": {"type": "string", "description": "The ID of the user who owns the task"}
            },
            "required": ["task_id", "user_id"]
        }
    )
    
    # Register the handler
    tool.handler = handler
    
    return tool