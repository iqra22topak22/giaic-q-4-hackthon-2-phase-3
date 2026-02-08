from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.tasks.service import (
    get_tasks_for_user,
    get_task_by_id_and_user,
    create_task_for_user,
    update_task_for_user,
    delete_task_for_user,
    toggle_task_completion,
    create_multiple_tasks_for_user
)
from app.tasks.schemas import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskListResponse,
    TaskCompletionUpdate,
    SuccessResponse,
    BulkTaskCreateRequest,
    BulkTaskCreateResponse
)
from app.database import get_async_session
from app.core.security import get_current_user, security
from fastapi.security import HTTPAuthorizationCredentials

from app.config import settings

router = APIRouter(tags=["tasks"])

@router.get("/tasks", response_model=TaskListResponse)
async def get_tasks_with_query_param(
    completed: bool = None,
    limit: int = 50,
    offset: int = 0,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Retrieve all tasks for the logged-in user (using auth).
    """
    tasks, total_count = await get_tasks_for_user(
        session, current_user_id, completed, limit, offset
    )

    task_responses = [
        TaskResponse(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            updated_at=task.updated_at
        )
        for task in tasks
    ]

    return TaskListResponse(
        tasks=task_responses,
        total_count=total_count,
        limit=limit,
        offset=offset
    )

@router.get("/{user_id}/tasks", response_model=TaskListResponse)
async def get_tasks_by_user_id(
    user_id: str,
    completed: bool = None,
    limit: int = 50,
    offset: int = 0,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Retrieve all tasks for a specific user (matching auth user ID with path param).
    """
    # Verify that the user_id in the path matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Cannot access another user's tasks"
        )

    tasks, total_count = await get_tasks_for_user(
        session, user_id, completed, limit, offset
    )

    task_responses = [
        TaskResponse(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            updated_at=task.updated_at
        )
        for task in tasks
    ]

    return TaskListResponse(
        tasks=task_responses,
        total_count=total_count,
        limit=limit,
        offset=offset
    )


@router.post("/tasks", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def create_task_with_auth(
    task_data: TaskCreate,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Create a new task for the logged-in user (using auth).
    """
    # Validate input
    if not task_data.title or len(task_data.title.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title is required and cannot be empty"
        )

    if task_data.description and len(task_data.description) > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Description must be 1000 characters or less"
        )

    db_task = await create_task_for_user(session, task_data, current_user_id)

    return SuccessResponse(
        success=True,
        message="Task created successfully",
        data={
            "id": db_task.id,
            "user_id": db_task.user_id,
            "title": db_task.title,
            "description": db_task.description,
            "completed": db_task.completed,
            "created_at": db_task.created_at.isoformat(),
            "updated_at": db_task.updated_at.isoformat()
        }
    )


@router.post("/{user_id}/tasks", response_model=SuccessResponse, status_code=status.HTTP_201_CREATED)
async def create_task_by_user_id(
    user_id: str,
    task_data: TaskCreate,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Create a new task for a specific user (matching auth user ID with path param).
    """
    # Verify that the user_id in the path matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Cannot create tasks for another user"
        )

    # Validate input
    if not task_data.title or len(task_data.title.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title is required and cannot be empty"
        )

    if task_data.description and len(task_data.description) > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Description must be 1000 characters or less"
        )

    db_task = await create_task_for_user(session, task_data, user_id)

    return SuccessResponse(
        success=True,
        message="Task created successfully",
        data={
            "id": db_task.id,
            "user_id": db_task.user_id,
            "title": db_task.title,
            "description": db_task.description,
            "completed": db_task.completed,
            "created_at": db_task.created_at.isoformat(),
            "updated_at": db_task.updated_at.isoformat()
        }
    )


@router.get("/tasks/{task_id}", response_model=SuccessResponse)
async def get_task_with_auth(
    task_id: int,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Retrieve a specific task by ID for the logged-in user (using auth).
    """
    task = await get_task_by_id_and_user(session, task_id, current_user_id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or does not belong to the user"
        )

    return SuccessResponse(
        success=True,
        data={
            "id": task.id,
            "user_id": task.user_id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat()
        }
    )


@router.get("/{user_id}/tasks/{task_id}", response_model=SuccessResponse)
async def get_task_by_user_id(
    user_id: str,
    task_id: int,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Retrieve a specific task by ID for a specific user (matching auth user ID with path param).
    """
    # Verify that the user_id in the path matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Cannot access another user's tasks"
        )

    task = await get_task_by_id_and_user(session, task_id, user_id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or does not belong to the user"
        )

    return SuccessResponse(
        success=True,
        data={
            "id": task.id,
            "user_id": task.user_id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat()
        }
    )


@router.put("/tasks/{task_id}", response_model=SuccessResponse)
async def update_task_with_auth(
    task_id: int,
    task_update: TaskUpdate,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Update an existing task for the logged-in user (using auth).
    """
    # Validate input if provided
    if task_update.title is not None:
        if not task_update.title or len(task_update.title.strip()) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Title cannot be empty"
            )

    if task_update.description is not None and len(task_update.description) > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Description must be 1000 characters or less"
        )

    updated_task = await update_task_for_user(session, task_id, task_update, current_user_id)

    return SuccessResponse(
        success=True,
        message="Task updated successfully",
        data={
            "id": updated_task.id,
            "user_id": updated_task.user_id,
            "title": updated_task.title,
            "description": updated_task.description,
            "completed": updated_task.completed,
            "created_at": updated_task.created_at.isoformat(),
            "updated_at": updated_task.updated_at.isoformat()
        }
    )


@router.put("/{user_id}/tasks/{task_id}", response_model=SuccessResponse)
async def update_task_by_user_id(
    user_id: str,
    task_id: int,
    task_update: TaskUpdate,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Update an existing task for a specific user (matching auth user ID with path param).
    """
    # Verify that the user_id in the path matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Cannot update another user's tasks"
        )

    # Validate input if provided
    if task_update.title is not None:
        if not task_update.title or len(task_update.title.strip()) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Title cannot be empty"
            )

    if task_update.description is not None and len(task_update.description) > 1000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Description must be 1000 characters or less"
        )

    updated_task = await update_task_for_user(session, task_id, task_update, user_id)

    return SuccessResponse(
        success=True,
        message="Task updated successfully",
        data={
            "id": updated_task.id,
            "user_id": updated_task.user_id,
            "title": updated_task.title,
            "description": updated_task.description,
            "completed": updated_task.completed,
            "created_at": updated_task.created_at.isoformat(),
            "updated_at": updated_task.updated_at.isoformat()
        }
    )


@router.delete("/tasks/{task_id}", response_model=SuccessResponse)
async def delete_task_with_auth(
    task_id: int,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Delete a specific task by ID for the logged-in user (using auth).
    """
    success = await delete_task_for_user(session, task_id, current_user_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or does not belong to the user"
        )

    return SuccessResponse(
        success=True,
        message="Task deleted successfully"
    )


@router.delete("/{user_id}/tasks/{task_id}", response_model=SuccessResponse)
async def delete_task_by_user_id(
    user_id: str,
    task_id: int,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Delete a specific task by ID for a specific user (matching auth user ID with path param).
    """
    # Verify that the user_id in the path matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Cannot delete another user's tasks"
        )

    success = await delete_task_for_user(session, task_id, user_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or does not belong to the user"
        )

    return SuccessResponse(
        success=True,
        message="Task deleted successfully"
    )


@router.patch("/tasks/{task_id}/complete", response_model=SuccessResponse)
async def toggle_task_completion_with_auth(
    task_id: int,
    completion_data: TaskCompletionUpdate,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Toggle the completion status of a specific task for the logged-in user (using auth).
    """
    updated_task = await toggle_task_completion(session, task_id, completion_data.completed, current_user_id)

    return SuccessResponse(
        success=True,
        message="Task completion status updated successfully",
        data={
            "id": updated_task.id,
            "user_id": updated_task.user_id,
            "title": updated_task.title,
            "description": updated_task.description,
            "completed": updated_task.completed,
            "created_at": updated_task.created_at.isoformat(),
            "updated_at": updated_task.updated_at.isoformat()
        }
    )


@router.patch("/{user_id}/tasks/{task_id}/complete", response_model=SuccessResponse)
async def toggle_task_completion_by_user_id(
    user_id: str,
    task_id: int,
    completion_data: TaskCompletionUpdate,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Toggle the completion status of a specific task for a specific user (matching auth user ID with path param).
    """
    # Verify that the user_id in the path matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Cannot update another user's tasks"
        )

    updated_task = await toggle_task_completion(session, task_id, completion_data.completed, user_id)

    return SuccessResponse(
        success=True,
        message="Task completion status updated successfully",
        data={
            "id": updated_task.id,
            "user_id": updated_task.user_id,
            "title": updated_task.title,
            "description": updated_task.description,
            "completed": updated_task.completed,
            "created_at": updated_task.created_at.isoformat(),
            "updated_at": updated_task.updated_at.isoformat()
        }
    )


@router.post("/tasks/bulk", response_model=BulkTaskCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_multiple_tasks_with_auth(
    bulk_request: BulkTaskCreateRequest,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Create multiple tasks for the logged-in user (using auth).
    """
    # Validate input
    if not bulk_request.tasks or len(bulk_request.tasks) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one task must be provided"
        )

    if len(bulk_request.tasks) > 100:  # Limit bulk creation to 100 tasks at a time
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot create more than 100 tasks at once"
        )

    for task_data in bulk_request.tasks:
        if not task_data.title or len(task_data.title.strip()) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each task must have a non-empty title"
            )

        if task_data.description and len(task_data.description) > 1000:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each task description must be 1000 characters or less"
            )

    created_tasks = await create_multiple_tasks_for_user(session, bulk_request.tasks, current_user_id)

    # Convert to response format
    task_responses = [
        TaskResponse(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            updated_at=task.updated_at
        )
        for task in created_tasks
    ]

    return BulkTaskCreateResponse(
        success=True,
        message=f"{len(created_tasks)} tasks created successfully",
        data=task_responses
    )


@router.post("/{user_id}/tasks/bulk", response_model=BulkTaskCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_multiple_tasks_by_user_id(
    user_id: str,
    bulk_request: BulkTaskCreateRequest,
    current_user_id: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """
    Create multiple tasks for a specific user (matching auth user ID with path param).
    """
    # Verify that the user_id in the path matches the authenticated user
    if user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Cannot create tasks for another user"
        )

    # Validate input
    if not bulk_request.tasks or len(bulk_request.tasks) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one task must be provided"
        )

    if len(bulk_request.tasks) > 100:  # Limit bulk creation to 100 tasks at a time
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot create more than 100 tasks at once"
        )

    for task_data in bulk_request.tasks:
        if not task_data.title or len(task_data.title.strip()) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each task must have a non-empty title"
            )

        if task_data.description and len(task_data.description) > 1000:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each task description must be 1000 characters or less"
            )

    created_tasks = await create_multiple_tasks_for_user(session, bulk_request.tasks, user_id)

    # Convert to response format
    task_responses = [
        TaskResponse(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            updated_at=task.updated_at
        )
        for task in created_tasks
    ]

    return BulkTaskCreateResponse(
        success=True,
        message=f"{len(created_tasks)} tasks created successfully",
        data=task_responses
    )