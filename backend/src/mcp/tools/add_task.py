"""MCP tool for adding tasks via the AI agent."""
import json
from typing import Dict, Any
from mcp.types import Tool
from mcp.server import NotificationOptions
import logging

# Import the existing task service from the Phase II implementation
from app.tasks.service import create_task_for_user
from app.models.task import TaskCreate
from sqlmodel.ext.asyncio.session import AsyncSession


async def add_task_tool(session: AsyncSession) -> Tool:
    """Create the add_task MCP tool.

    Args:
        session: Database session to use for operations

    Returns:
        Configured MCP Tool for adding tasks
    """
    async def handler(params: Dict[str, Any]) -> Dict[str, Any]:
        """Handler for the add_task tool.

        Expected params:
        - title: str - The title of the task
        - description: str - The description of the task (optional)
        - user_id: str - The ID of the user creating the task
        """
        try:
            # Extract parameters
            title = params.get("title")
            description = params.get("description", "")
            user_id = params.get("user_id")

            # Validate required parameters
            if not title:
                return {
                    "error": {
                        "type": "invalid_arguments",
                        "message": "Missing required parameter: title"
                    }
                }

            if not user_id:
                return {
                    "error": {
                        "type": "invalid_arguments",
                        "message": "Missing required parameter: user_id"
                    }
                }

            # Create task using the service
            task_create = TaskCreate(title=title, description=description, completed=False)
            db_task = await create_task_for_user(session, task_create, user_id)

            # Return success response
            return {
                "content": [{
                    "type": "text",
                    "text": f"Successfully added task '{db_task.title}' with ID {db_task.id}"
                }],
                "result": {
                    "success": True,
                    "task_id": db_task.id,
                    "task_title": db_task.title
                }
            }

        except Exception as e:
            logging.error(f"Error in add_task tool: {str(e)}")
            return {
                "error": {
                    "type": "internal_error",
                    "message": f"Failed to add task: {str(e)}"
                }
            }

    # Define the tool
    tool = Tool(
        name="add_task",
        description="Add a new task to the user's todo list",
        input_schema={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "The title of the task to add"},
                "description": {"type": "string", "description": "The description of the task (optional)"},
                "user_id": {"type": "string", "description": "The ID of the user creating the task"}
            },
            "required": ["title", "user_id"]
        }
    )

    # Register the handler
    tool.handler = handler

    return tool