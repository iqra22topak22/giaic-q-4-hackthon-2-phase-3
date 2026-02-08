from typing import List, Optional
from sqlmodel import select, func
from sqlmodel.ext.asyncio.session import AsyncSession
from app.models.task import Task, TaskCreate, TaskUpdate


class TaskService:
    """
    Service class for handling task-related business logic.
    """

    @staticmethod
    async def create_task(db: AsyncSession, user_id: str, task_create: TaskCreate) -> Task:
        """
        Create a new task for a user.
        
        Args:
            db: Database session
            user_id: ID of the user creating the task
            task_create: Task creation data
            
        Returns:
            Created Task object
        """
        # Create task object with user_id and provided data
        task = Task(
            user_id=user_id,
            title=task_create.title,
            description=task_create.description,
            completed=task_create.completed
        )
        
        # Add to database
        db.add(task)
        await db.commit()
        await db.refresh(task)
        
        return task

    @staticmethod
    async def get_task_by_id(db: AsyncSession, user_id: str, task_id: int) -> Optional[Task]:
        """
        Get a specific task by ID for a user.
        
        Args:
            db: Database session
            user_id: ID of the user
            task_id: ID of the task
            
        Returns:
            Task object if found, None otherwise
        """
        # Query for the task with user_id filter to ensure ownership
        result = await db.exec(
            select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
        )
        return result.first()

    @staticmethod
    async def get_tasks_by_user(
        db: AsyncSession, 
        user_id: str, 
        completed: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0
    ) -> tuple[List[Task], int]:
        """
        Get all tasks for a user with optional filters.
        
        Args:
            db: Database session
            user_id: ID of the user
            completed: Filter by completion status (optional)
            limit: Maximum number of tasks to return
            offset: Number of tasks to skip
            
        Returns:
            Tuple of (list of tasks, total count)
        """
        # Build query with user_id filter
        query = select(Task).where(Task.user_id == user_id)
        
        # Apply completion filter if specified
        if completed is not None:
            query = query.where(Task.completed == completed)
            
        # Apply pagination
        query = query.offset(offset).limit(limit)
        
        result = await db.exec(query)
        tasks = result.all()
        
        # Get total count for pagination metadata
        count_query = select(func.count(Task.id)).where(Task.user_id == user_id)
        if completed is not None:
            count_query = count_query.where(Task.completed == completed)
        total_count = await db.exec(count_query)
        count = total_count.one()
        
        return tasks, count

    @staticmethod
    async def update_task(
        db: AsyncSession, 
        user_id: str, 
        task_id: int, 
        task_update: TaskUpdate
    ) -> Optional[Task]:
        """
        Update an existing task for a user.
        
        Args:
            db: Database session
            user_id: ID of the user
            task_id: ID of the task to update
            task_update: Task update data
            
        Returns:
            Updated Task object if successful, None if task not found
        """
        # Get the existing task with user_id filter to ensure ownership
        task = await TaskService.get_task_by_id(db, user_id, task_id)
        if not task:
            return None
            
        # Update the task properties with provided values
        if task_update.title is not None:
            task.title = task_update.title
        if task_update.description is not None:
            task.description = task_update.description
        if task_update.completed is not None:
            task.completed = task_update.completed
            
        # Update the updated_at timestamp
        task.updated_at = func.now()
        
        # Commit changes
        db.add(task)
        await db.commit()
        await db.refresh(task)
        
        return task

    @staticmethod
    async def delete_task(db: AsyncSession, user_id: str, task_id: int) -> bool:
        """
        Delete a specific task for a user.
        
        Args:
            db: Database session
            user_id: ID of the user
            task_id: ID of the task to delete
            
        Returns:
            True if deletion was successful, False if task not found
        """
        # Get the existing task with user_id filter to ensure ownership
        task = await TaskService.get_task_by_id(db, user_id, task_id)
        if not task:
            return False
            
        # Delete the task
        await db.delete(task)
        await db.commit()
        
        return True

    @staticmethod
    async def toggle_task_completion(db: AsyncSession, user_id: str, task_id: int) -> Optional[Task]:
        """
        Toggle the completion status of a task for a user.
        
        Args:
            db: Database session
            user_id: ID of the user
            task_id: ID of the task to toggle
            
        Returns:
            Updated Task object if successful, None if task not found
        """
        # Get the existing task with user_id filter to ensure ownership
        task = await TaskService.get_task_by_id(db, user_id, task_id)
        if not task:
            return None
            
        # Toggle the completion status
        task.completed = not task.completed
        
        # Update the updated_at timestamp
        task.updated_at = func.now()
        
        # Commit changes
        db.add(task)
        await db.commit()
        await db.refresh(task)
        
        return task