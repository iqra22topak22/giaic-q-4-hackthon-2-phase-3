"""MCP tool for listing tasks via the AI agent."""
import json
from typing import Dict, Any
from mcp.types import Tool
import logging

# Import the existing task service from the Phase II implementation
from app.services.task_service import TaskService


async def list_tasks_tool(task_service: TaskService) -> Tool:
    """Create the list_tasks MCP tool.
    
    Args:
        task_service: Instance of the task service to use for operations
        
    Returns:
        Configured MCP Tool for listing tasks
    """
    async def handler(params: Dict[str, Any]) -> Dict[str, Any]:
        """Handler for the list_tasks tool.
        
        Expected params:
        - user_id: str - The ID of the user whose tasks to list
        - status: str - Filter by task status (optional: 'pending', 'completed', 'all')
        """
        try:
            # Extract parameters
            user_id = params.get("user_id")
            status = params.get("status", "all")  # Default to showing all tasks
            
            # Validate required parameters
            if not user_id:
                return {
                    "error": {
                        "type": "invalid_arguments",
                        "message": "Missing required parameter: user_id"
                    }
                }
            
            # Get tasks using the service
            db_tasks = task_service.get_tasks_by_user_with_session(user_id)
            
            # Filter by status if specified
            if status != "all":
                if status == "pending":
                    db_tasks = [task for task in db_tasks if not task.completed]
                elif status == "completed":
                    db_tasks = [task for task in db_tasks if task.completed]
            
            # Format the response
            if not db_tasks:
                task_list_text = "No tasks found."
            else:
                task_list_text = "Your tasks:\n"
                for i, task in enumerate(db_tasks, 1):
                    status = "✓" if task.completed else "○"
                    task_list_text += f"{i}. [{status}] {task.title}\n"
                    if task.description:
                        task_list_text += f"   Description: {task.description}\n"
            
            # Return success response
            return {
                "content": [{
                    "type": "text",
                    "text": task_list_text
                }],
                "result": {
                    "success": True,
                    "task_count": len(db_tasks),
                    "tasks": [
                        {
                            "id": task.id,
                            "title": task.title,
                            "description": task.description,
                            "completed": task.completed,
                            "created_at": task.created_at.isoformat() if task.created_at else None
                        } for task in db_tasks
                    ]
                }
            }
            
        except Exception as e:
            logging.error(f"Error in list_tasks tool: {str(e)}")
            return {
                "error": {
                    "type": "internal_error",
                    "message": f"Failed to list tasks: {str(e)}"
                }
            }
    
    # Define the tool
    tool = Tool(
        name="list_tasks",
        description="List all tasks for a specific user",
        input_schema={
            "type": "object",
            "properties": {
                "user_id": {"type": "string", "description": "The ID of the user whose tasks to list"},
                "status": {
                    "type": "string",
                    "enum": ["all", "pending", "completed"],
                    "description": "Filter tasks by status (default: all)"
                }
            },
            "required": ["user_id"]
        }
    )
    
    # Register the handler
    tool.handler = handler
    
    return tool