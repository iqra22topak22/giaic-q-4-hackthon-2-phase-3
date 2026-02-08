"""Chat API endpoint for the Todo AI Chatbot."""
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request
from pydantic import BaseModel
import logging
import json

from app.models.conversation import ConversationCreate
from app.models.message import MessageCreate, MessageRole
from app.agents.todo_agent import todo_agent
from app.database import get_async_session
from app.auth import get_current_user_optional
from sqlmodel.ext.asyncio.session import AsyncSession
from app.exceptions import ValidationError
from slowapi import Limiter
from slowapi.util import get_remote_address


router = APIRouter()

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


class ChatRequest(BaseModel):
    """Request model for the chat endpoint."""
    message: str
    conversation_id: Optional[int] = None
    metadata: Optional[dict] = None


class ChatResponse(BaseModel):
    """Response model for the chat endpoint."""
    conversation_id: int
    content: str  # Changed from 'response' to 'content' to match frontend expectation
    tool_calls: list
    timestamp: str


async def execute_tool_call(tool_call, user_id: str, session: AsyncSession):
    """Execute a single tool call and return the result."""
    from app.tasks.service import create_task_for_user, get_tasks_for_user, update_task_for_user, delete_task_for_user
    from app.models.task import TaskCreate, TaskUpdate, Task
    from sqlmodel import select

    tool_name = tool_call["function"]["name"]
    arguments = tool_call["function"]["arguments"]

    # Ensure user_id is in the arguments
    arguments["user_id"] = user_id

    try:
        # Execute the appropriate tool based on its name
        if tool_name == "add_task":
            title = arguments.get("title")
            description = arguments.get("description", "")

            if not title:
                return {
                    "tool_call_id": tool_call["id"],
                    "error": "Missing required parameter: title"
                }

            # Create a new task
            task_create = TaskCreate(title=title, description=description, completed=False)
            db_task = await create_task_for_user(session, task_create, user_id)

            return {
                "tool_call_id": tool_call["id"],
                "result": f"Successfully added task '{db_task.title}' with ID {db_task.id}"
            }
        elif tool_name == "list_tasks":
            # Get all tasks for the user
            tasks, _ = await get_tasks_for_user(session, user_id)  # Second value is total_count
            task_list = [f"ID: {task.id}, Title: {task.title}, Completed: {task.completed}" for task in tasks]

            if not task_list:
                return {
                    "tool_call_id": tool_call["id"],
                    "result": "You have no tasks."
                }
            else:
                return {
                    "tool_call_id": tool_call["id"],
                    "result": f"You have {len(tasks)} tasks:\n" + "\n".join(task_list)
                }
        elif tool_name == "complete_task":
            task_id = arguments.get("task_id")

            if not task_id:
                return {
                    "tool_call_id": tool_call["id"],
                    "error": "Missing required parameter: task_id"
                }

            # Find the task to update
            statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
            result = await session.exec(statement)
            db_task = result.first()

            if not db_task:
                return {
                    "tool_call_id": tool_call["id"],
                    "error": f"Task with ID {task_id} not found or doesn't belong to user"
                }

            # Update the task as completed
            task_update = TaskUpdate(completed=True)
            updated_task = await update_task_for_user(session, task_id, task_update, user_id)

            return {
                "tool_call_id": tool_call["id"],
                "result": f"Successfully marked task '{updated_task.title}' as completed"
            }
        elif tool_name == "delete_task":
            task_id = arguments.get("task_id")

            if not task_id:
                return {
                    "tool_call_id": tool_call["id"],
                    "error": "Missing required parameter: task_id"
                }

            # Delete the task
            success = await delete_task_for_user(session, task_id, user_id)

            if success:
                return {
                    "tool_call_id": tool_call["id"],
                    "result": f"Successfully deleted task with ID {task_id}"
                }
            else:
                return {
                    "tool_call_id": tool_call["id"],
                    "error": f"Failed to delete task with ID {task_id}. Task may not exist or not belong to user."
                }
        elif tool_name == "update_task":
            task_id = arguments.get("task_id")

            if not task_id:
                return {
                    "tool_call_id": tool_call["id"],
                    "error": "Missing required parameter: task_id"
                }

            # Prepare update data
            update_data = {}
            if "title" in arguments:
                update_data["title"] = arguments["title"]
            if "description" in arguments:
                update_data["description"] = arguments["description"]
            if "completed" in arguments:
                update_data["completed"] = arguments["completed"]

            # Create TaskUpdate object
            task_update = TaskUpdate(**{k: v for k, v in update_data.items()})

            # Update the task
            updated_task = await update_task_for_user(session, task_id, task_update, user_id)

            if updated_task:
                return {
                    "tool_call_id": tool_call["id"],
                    "result": f"Successfully updated task with ID {task_id}"
                }
            else:
                return {
                    "tool_call_id": tool_call["id"],
                    "error": f"Failed to update task with ID {task_id}. Task may not exist or not belong to user."
                }
        else:
            return {
                "tool_call_id": tool_call["id"],
                "error": f"Unknown tool: {tool_name}"
            }
    except Exception as e:
        return {
            "tool_call_id": tool_call["id"],
            "error": f"Error executing tool {tool_name}: {str(e)}"
        }


@router.post("/{user_id}/chat", response_model=ChatResponse)
@limiter.limit("10/minute")  # Allow 10 requests per minute per IP
async def chat_endpoint(
    request: Request,
    user_id: str,
    chat_request: ChatRequest,  # Renamed to avoid conflict with FastAPI Request
    session: AsyncSession = Depends(get_async_session)
):
    """Stateless chat endpoint that processes natural language requests.

    This endpoint follows the 7-step process:
    1. Verify JWT token and extract user identity
    2. Validate that URL user_id matches JWT user_id
    3. Load conversation history from database (if continuing)
    4. Store incoming user message in database
    5. Build message array with history and new message
    6. Execute AI agent with MCP tools
    7. Capture all tool calls and their results
    8. Generate natural language response
    9. Persist assistant response to database
    10. Return response with tool call information
    """
    # Step 1 & 2: Verify JWT token and validate user_id
    from app.config import settings
    from app.auth import verify_token
    from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

    # Determine the current user ID based on environment
    if settings.ENVIRONMENT in ["development", "local_with_db"]:
        # In development, allow access to any user ID without strict validation
        current_user_id = user_id
    else:
        # In production, require strict validation
        # Get the current user ID from the token manually
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            raise HTTPException(
                status_code=401,
                detail="Authorization header is missing",
                headers={"WWW-Authenticate": "Bearer"},
            )

        try:
            scheme, param = auth_header.split(" ", 1)
            if scheme.lower() != "bearer":
                raise HTTPException(
                    status_code=401,
                    detail="Invalid authentication scheme",
                    headers={"WWW-Authenticate": "Bearer"},
                )
        except ValueError:
            raise HTTPException(
                status_code=401,
                detail="Invalid authorization header format",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Verify the token and extract user_id
        try:
            payload = verify_token(param)
            current_user_id = payload.get("user_id") or payload.get("sub")
            if not current_user_id:
                raise HTTPException(
                    status_code=401,
                    detail="Could not validate credentials",
                    headers={"WWW-Authenticate": "Bearer"},
                )
        except HTTPException:
            # Re-raise HTTP exceptions (like 401)
            raise
        except Exception:
            # If any error occurs during auth, raise 401
            raise HTTPException(status_code=401, detail="Invalid or expired token")

        if current_user_id != user_id:
            raise HTTPException(status_code=403, detail="Access denied: user_id in path does not match JWT user_id")

    # Validate request body
    if not chat_request.message or not chat_request.message.strip():
        raise ValidationError(message="Message content is required and cannot be empty", code="EMPTY_MESSAGE")

    # Log the incoming chat request
    logging.info(f"Chat request received for user {user_id}", extra={
        "user_id": user_id,
        "request_size": len(chat_request.message),
        "has_conversation_id": bool(chat_request.conversation_id)
    })

    # Import models here to avoid circular imports
    from app.models.conversation import Conversation
    from app.models.message import Message

    # Step 3: Load conversation history from database (if continuing)
    conversation = None
    if chat_request.conversation_id:
        from sqlmodel import select
        statement = select(Conversation).where(Conversation.id == chat_request.conversation_id)
        result = await session.exec(statement)
        conversation = result.first()

        # Verify that the conversation belongs to the current user
        if conversation and conversation.user_id != user_id:
            raise HTTPException(status_code=403, detail="Access denied: conversation does not belong to user")

    # If no valid conversation was found, create a new one
    if not conversation:
        conversation_data = ConversationCreate(
            title=chat_request.message[:50] + "..." if len(chat_request.message) > 50 else chat_request.message,
            user_id=user_id,
            metadata=chat_request.metadata
        )
        conversation = Conversation.model_validate(conversation_data, from_attributes=True)
        session.add(conversation)
        await session.commit()
        await session.refresh(conversation)

    # Step 4: Store incoming user message in database
    user_message = Message(
        conversation_id=conversation.id,
        role=MessageRole.user,
        content=chat_request.message
    )
    session.add(user_message)
    await session.commit()
    await session.refresh(user_message)

    # Step 5-7: Execute AI agent with MCP tools
    try:
        start_time = datetime.utcnow()
        logging.info(f"Starting AI agent processing for user {user_id}", extra={
            "user_id": user_id,
            "conversation_id": conversation.id
        })

        # In a real implementation, we would pass the conversation history to the agent
        # For now, we'll just pass the current message
        # Commit the session before calling the agent to avoid async issues
        await session.commit()

        # Execute the agent in a separate thread to avoid blocking
        import asyncio
        from concurrent.futures import ThreadPoolExecutor
        loop = asyncio.get_event_loop()

        try:
            with ThreadPoolExecutor() as executor:
                agent_result = await loop.run_in_executor(
                    executor,
                    todo_agent.run,
                    chat_request.message,
                    user_id
                )
        except Exception as e:
            # If there's an issue with the agent (e.g., API key not set), return a mock response
            logging.warning(f"Agent execution failed: {str(e)}. Returning mock response.")
            agent_result = {
                "response": "Hello! This is a mock response. The AI agent is not properly configured.",
                "tool_calls": [],
                "user_id": user_id
            }

        # Log agent execution time
        agent_execution_time = (datetime.utcnow() - start_time).total_seconds()
        logging.info(f"AI agent processing completed for user {user_id}", extra={
            "user_id": user_id,
            "execution_time_seconds": agent_execution_time,
            "has_tool_calls": bool(agent_result.get("tool_calls", []))
        })

        # Get the initial response and tool calls from the agent
        response_text = agent_result.get("response", "I'm sorry, I couldn't process that request.")
        tool_calls = agent_result.get("tool_calls", [])

        # Log tool calls if any
        if tool_calls:
            logging.info(f"Tool calls detected for user {user_id}", extra={
                "user_id": user_id,
                "conversation_id": conversation.id,
                "tool_call_count": len(tool_calls),
                "tool_names": [tc["function"]["name"] for tc in tool_calls]
            })

        # Execute any tool calls returned by the agent
        tool_results = []
        if tool_calls:
            tool_start_time = datetime.utcnow()
            for tool_call in tool_calls:
                result = await execute_tool_call(tool_call, user_id, session)
                tool_results.append(result)

                # Update the response text based on tool results
                # In a real implementation, we might send these results back to the LLM
                # for a final response synthesis
                if "error" not in result:
                    response_text = f"I've processed your request. {result['result']}"

                # Log individual tool call results
                if "error" in result:
                    logging.warning(f"Tool call error for user {user_id}", extra={
                        "user_id": user_id,
                        "tool_call_id": result.get("tool_call_id"),
                        "error": result.get("error")
                    })
                else:
                    logging.info(f"Tool call executed successfully for user {user_id}", extra={
                        "user_id": user_id,
                        "tool_call_id": result.get("tool_call_id"),
                        "result": result.get("result")
                    })

            tool_execution_time = (datetime.utcnow() - tool_start_time).total_seconds()
            logging.info(f"Tool execution completed for user {user_id}", extra={
                "user_id": user_id,
                "execution_time_seconds": tool_execution_time,
                "tool_count": len(tool_calls)
            })

        # Step 8: Generate natural language response (potentially updated after tool execution)
        # The response_text may have been updated based on tool results

        # Step 9: Persist assistant response to database
        assistant_message = Message(
            conversation_id=conversation.id,
            role=MessageRole.assistant,
            content=response_text,
            tool_calls=tool_calls
        )
        session.add(assistant_message)
        await session.commit()
        await session.refresh(assistant_message)

        # Log the completion
        total_processing_time = (datetime.utcnow() - start_time).total_seconds()
        logging.info(f"Chat request completed for user {user_id}", extra={
            "user_id": user_id,
            "conversation_id": conversation.id,
            "total_processing_time_seconds": total_processing_time,
            "response_length": len(response_text)
        })

        # Step 10: Return response with tool call information
        return ChatResponse(
            conversation_id=conversation.id,
            content=response_text,
            tool_calls=tool_calls,
            timestamp=datetime.utcnow().isoformat()
        )

    except ValidationError as e:
        logging.warning(f"Validation error in chat request: {str(e)}")
        raise HTTPException(status_code=422, detail=f"Validation error: {e.message}")
    except Exception as e:
        logging.error(f"Error processing chat request: {str(e)}")
        raise HTTPException(status_code=500, detail=f"An error occurred while processing your request: {str(e)}")