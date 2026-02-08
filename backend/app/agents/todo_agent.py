"""OpenAI Agent wrapper for Todo AI Chatbot.

This module implements the OpenAI agent that interacts with the todo application
through the MCP tools.
"""
import os
from typing import Dict, Any, List
from openai import OpenAI
import json


class TodoAgent:
    """Wrapper for OpenAI agent that manages todos."""

    def __init__(self):
        """Initialize the TodoAgent (client will be initialized when first used)."""
        self._client = None

        # Define the agent's instructions
        self.instructions = """
        You are a helpful assistant that helps users manage their todos.
        You can add, list, complete, update, and delete tasks.
        Always confirm actions with the user before making changes.
        """

    @property
    def client(self):
        """Lazy initialization of the OpenAI client."""
        if self._client is None:
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY environment variable is not set")
            self._client = OpenAI(api_key=api_key)
        return self._client

    def run(self, user_input: str, user_id: str) -> Dict[str, Any]:
        """Run the agent with the given user input and user context.

        Args:
            user_input: The natural language input from the user
            user_id: The ID of the authenticated user

        Returns:
            Dictionary containing the agent's response and any tool calls
        """
        # Define the available tools that the agent can use
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "add_task",
                    "description": "Add a new task to the user's todo list",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "description": "The title of the task to add"},
                            "description": {"type": "string", "description": "The description of the task (optional)"},
                            "user_id": {"type": "string", "description": "The ID of the user creating the task"}
                        },
                        "required": ["title", "user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "List all tasks for the user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {"type": "string", "description": "The ID of the user whose tasks to list"}
                        },
                        "required": ["user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_task",
                    "description": "Mark a task as completed",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "integer", "description": "The ID of the task to complete"},
                            "user_id": {"type": "string", "description": "The ID of the user whose task to complete"}
                        },
                        "required": ["task_id", "user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Delete a task from the user's list",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "integer", "description": "The ID of the task to delete"},
                            "user_id": {"type": "string", "description": "The ID of the user whose task to delete"}
                        },
                        "required": ["task_id", "user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Update the details of a task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {"type": "integer", "description": "The ID of the task to update"},
                            "title": {"type": "string", "description": "The new title for the task (optional)"},
                            "description": {"type": "string", "description": "The new description for the task (optional)"},
                            "completed": {"type": "boolean", "description": "Whether the task is completed (optional)"},
                            "user_id": {"type": "string", "description": "The ID of the user whose task to update"}
                        },
                        "required": ["task_id", "user_id"]
                    }
                }
            }
        ]

        try:
            # Make a request to OpenAI with the tools
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",  # or gpt-4 if available
                messages=[
                    {"role": "system", "content": self.instructions},
                    {"role": "user", "content": user_input}
                ],
                tools=tools,
                tool_choice="auto",
            )

            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls

            # If the model wants to call tools, execute them
            if tool_calls:
                # In a real implementation, we would execute the tools and return the results
                # For now, we'll return the tool calls for the API to handle
                tool_calls_list = []
                for tool_call in tool_calls:
                    tool_call_dict = {
                        "id": tool_call.id,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": json.loads(tool_call.function.arguments)
                        },
                        "type": tool_call.type
                    }
                    # Add user_id to the arguments if not present
                    if "user_id" not in tool_call_dict["function"]["arguments"]:
                        tool_call_dict["function"]["arguments"]["user_id"] = user_id
                    tool_calls_list.append(tool_call_dict)

                # Generate a final response after tool execution
                # For simplicity in this implementation, we'll return the tool calls
                # In a real implementation, we would execute the tools and get results
                return {
                    "response": f"Processing your request with tools...",
                    "tool_calls": tool_calls_list,
                    "user_id": user_id
                }
            else:
                # If no tools were called, return the assistant's response
                return {
                    "response": response_message.content,
                    "tool_calls": [],
                    "user_id": user_id
                }

        except Exception as e:
            # Handle any errors in the OpenAI API call
            return {
                "response": f"Sorry, I encountered an error processing your request: {str(e)}",
                "tool_calls": [],
                "user_id": user_id
            }


# Singleton instance
todo_agent = TodoAgent()