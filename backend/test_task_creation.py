"""Test script to verify task creation works with Neon database"""
import asyncio
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database import engine, create_db_and_tables
from app.models.task import Task, TaskCreate
from app.tasks.service import create_task_for_user


async def test_task_creation():
    print("Testing task creation...")
    
    try:
        # Create tables if they don't exist
        await create_db_and_tables()
        print("[OK] Tables verified/created")
        
        # Create a new task
        async with AsyncSession(engine) as session:
            task_data = TaskCreate(
                title="Test Task",
                description="This is a test task",
                completed=False
            )
            
            # Create the task using the service function
            # Using a mock user ID for testing
            created_task = await create_task_for_user(session, task_data, "test_user_123")
            print(f"[OK] Task created successfully: {created_task.title} (ID: {created_task.id})")
            
            # Verify the task was saved by retrieving it
            retrieved_task = await session.get(Task, created_task.id)
            if retrieved_task:
                print(f"[OK] Task retrieved from database: {retrieved_task.title}")
            else:
                print("[ERROR] Task not found in database after creation")
                
        print("\n[OK] Task creation test completed successfully!")
        
    except Exception as e:
        print(f"[ERROR] Task creation test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_task_creation())