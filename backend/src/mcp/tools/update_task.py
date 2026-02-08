"""MCP tool for updating tasks via the AI agent."""
import json
from typing import Dict, Any
from mcp.types import Tool
import logging

# Import the existing task service from the Phase II implementation
from app.services.task_service import TaskService


async def update_task_tool(task_service: TaskService) -> Tool:
    """Create the update_task MCP tool.
    
    Args:
        task_service: Instance of the task service to use for operations
        
    Returns:
        Configured MCP Tool for updating tasks
    """
    async def handler(params: Dict[str, Any]) -> Dict[str, Any]:
        """Handler for the update_task tool.
        
        Expected params:
        - task_id: int - The ID of the task to update
        - user_id: str - The ID of the user who owns the task
        - title: str - The new title for the task (optional)
        - description: str - The new description for the task (optional)
        - completed: bool - The new completion status for the task (optional)
        """
        try:
            # Extract parameters
            task_id = params.get("task_id")
            user_id = params.get("user_id")
            title = params.get("title")
            description = params.get("description")
            completed = params.get("completed")
            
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
            
            # Prepare update data
            update_data = {}
            if title is not None:
                update_data["title"] = title
            if description is not None:
                update_data["description"] = description
            if completed is not None:
                update_data["completed"] = completed
            
            # Validate that at least one field is being updated
            if not update_data:
                return {
                    "error": {
                        "type": "invalid_arguments",
                        "message": "At least one field (title, description, or completed) must be provided for update"
                    }
                }
            
            # Attempt to update the task using the service
            db_task = task_service.update_task_with_session(
                task_id=task_id,
                task_update=update_data,
                user_id=user_id
            )
            
            if not db_task:
                return {
                    "error": {
                        "type": "invalid_arguments",
                        "message": f"No task found with ID {task_id} for user {user_id}"
                    }
                }
            
            # Prepare response text
            changes_made = []
            if "title" in update_data:
                changes_made.append(f"title to '{update_data['title']}'")
            if "description" in update_data:
                changes_made.append(f"description to '{update_data['description']}'")
            if "completed" in update_data:
                status = "completed" if update_data["completed"] else "pending"
                changes_made.append(f"status to {status}")
            
            changes_text = ", ".join(changes_made)
            
            # Return success response
            return {
                "content": [{
                    "type": "text",
                    "text": f"Successfully updated task '{db_task.title}'. Changed {changes_text}."
                }],
                "result": {
                    "success": True,
                    "task_id": db_task.id,
                    "task_title": db_task.title,
                    "updated_fields": list(update_data.keys()),
                    "task_data": {
                        "id": db_task.id,
                        "title": db_task.title,
                        "description": db_task.description,
                        "completed": db_task.completed,
                        "created_at": db_task.created_at.isoformat() if db_task.created_at else None
                    }
                }
            }
            
        except Exception as e:
            logging.error(f"Error in update_task tool: {str(e)}")
            return {
                "error": {
                    "type": "internal_error",
                    "message": f"Failed to update task: {str(e)}"
                }
            }
    
    # Define the tool
    tool = Tool(
        name="update_task",
        description="Update an existing task in the user's todo list",
        input_schema={
            "type": "object",
            "properties": {
                "task_id": {"type": "integer", "description": "The ID of the task to update"},
                "user_id": {"type": "string", "description": "The ID of the user who owns the task"},
                "title": {"type": "string", "description": "The new title for the task (optional)"},
                "description": {"type": "string", "description": "The new description for the task (optional)"},
                "completed": {"type": "boolean", "description": "The new completion status for the task (optional)"}
            },
            "required": ["task_id", "user_id"]
        }
    )
    
    # Register the handler
    tool.handler = handler
    
    return tool