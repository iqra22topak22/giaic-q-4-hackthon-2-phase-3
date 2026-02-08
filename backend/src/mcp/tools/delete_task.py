"""MCP tool for deleting tasks via the AI agent."""
import json
from typing import Dict, Any
from mcp.types import Tool
import logging

# Import the existing task service from the Phase II implementation
from app.services.task_service import TaskService


async def delete_task_tool(task_service: TaskService) -> Tool:
    """Create the delete_task MCP tool.
    
    Args:
        task_service: Instance of the task service to use for operations
        
    Returns:
        Configured MCP Tool for deleting tasks
    """
    async def handler(params: Dict[str, Any]) -> Dict[str, Any]:
        """Handler for the delete_task tool.
        
        Expected params:
        - task_id: int - The ID of the task to delete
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
            
            # Attempt to delete the task using the service
            success = task_service.delete_task_with_session(task_id=task_id, user_id=user_id)
            
            if not success:
                return {
                    "error": {
                        "type": "invalid_arguments",
                        "message": f"Failed to delete task with ID {task_id} for user {user_id}. Task may not exist or user may not have permission."
                    }
                }
            
            # Return success response
            return {
                "content": [{
                    "type": "text",
                    "text": f"Successfully deleted task with ID {task_id}"
                }],
                "result": {
                    "success": True,
                    "task_id": task_id
                }
            }
            
        except Exception as e:
            logging.error(f"Error in delete_task tool: {str(e)}")
            return {
                "error": {
                    "type": "internal_error",
                    "message": f"Failed to delete task: {str(e)}"
                }
            }
    
    # Define the tool
    tool = Tool(
        name="delete_task",
        description="Delete a task from the user's todo list",
        input_schema={
            "type": "object",
            "properties": {
                "task_id": {"type": "integer", "description": "The ID of the task to delete"},
                "user_id": {"type": "string", "description": "The ID of the user who owns the task"}
            },
            "required": ["task_id", "user_id"]
        }
    )
    
    # Register the handler
    tool.handler = handler
    
    return tool