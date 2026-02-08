# Todo Web Application Backend

This is the backend API for the Todo Web Application, built with FastAPI and SQLModel, using Neon Serverless PostgreSQL as the database.

## Features

- JWT-based authentication with Better Auth integration
- Full CRUD operations for tasks
- User-based data isolation
- Task completion toggling
- Proper error handling and logging
- AI-powered chatbot for task management (Phase III)
- MCP server with tools for add_task, list_tasks, complete_task, delete_task, update_task
- Conversation persistence with history tracking
- Rate limiting for API protection
- Comprehensive logging for AI interactions

## Tech Stack

- Python 3.11+
- FastAPI
- SQLModel
- Neon Serverless PostgreSQL
- PyJWT
- Uvicorn

## API Endpoints

### Authentication Required

All endpoints require a valid JWT token in the Authorization header:

```
Authorization: Bearer <jwt_token_here>
```

### Task Management

- `GET /api/{user_id}/tasks` - Get all tasks for a user
- `POST /api/{user_id}/tasks` - Create a new task
- `GET /api/{user_id}/tasks/{id}` - Get a specific task
- `PUT /api/{user_id}/tasks/{id}` - Update a task
- `DELETE /api/{user_id}/tasks/{id}` - Delete a task
- `PATCH /api/{user_id}/tasks/{id}/complete` - Toggle task completion status

### AI Chatbot

- `POST /api/{user_id}/chat` - Interact with the AI assistant for task management
  - Accepts natural language input for task operations
  - Supports: adding, listing, completing, updating, and deleting tasks
  - Maintains conversation context and history
  - Requires valid JWT token in Authorization header

## Environment Variables

Create a `.env` file in the backend root directory with the following variables:

```env
DATABASE_URL=postgresql+psycopg2://username:password@host:port/database_name
BETTER_AUTH_SECRET=your_better_auth_shared_secret
BETTER_AUTH_URL=https://your-app.better-auth.com
ENVIRONMENT=development  # or production
SECRET_KEY=your-secret-key
OPENAI_API_KEY=your_openai_api_key  # Required for AI chatbot functionality
```

## Running the Application

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

The API will be available at `http://localhost:8000`.

## Running Tests

```bash
pytest tests/
```

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── config.py           # Configuration and environment variables
│   ├── database.py         # Database connection and session management
│   ├── auth.py             # JWT authentication utilities
│   ├── core/
│   │   └── security.py     # Security utilities
│   ├── models/
│   │   ├── __init__.py
│   │   ├── task.py         # Task model definition
│   │   ├── conversation.py # Conversation model for chatbot
│   │   └── message.py      # Message model for chatbot
│   ├── services/
│   │   ├── task_service.py     # Task business logic
│   │   ├── conversation_service.py # Conversation business logic
│   │   └── message_service.py  # Message business logic
│   ├── agents/
│   │   └── todo_agent.py       # AI agent for task management
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── tasks.py    # Task-related API endpoints
│   └── exceptions.py       # Custom exception handling
├── src/
│   ├── api/
│   │   └── chat.py         # Chat API endpoint
│   ├── models/
│   │   ├── conversation.py # Conversation model
│   │   └── message.py      # Message model
│   ├── services/
│   │   ├── conversation_service.py # Conversation service
│   │   └── message_service.py      # Message service
│   ├── agents/
│   │   └── todo_agent.py   # AI agent implementation
│   └── mcp/
│       ├── server.py       # MCP server implementation
│       └── tools/
│           ├── add_task.py
│           ├── list_tasks.py
│           ├── complete_task.py
│           ├── delete_task.py
│           └── update_task.py
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
└── tests/
    ├── __init__.py
    ├── conftest.py         # Test configuration
    ├── test_tasks.py       # Task API tests
    └── test_chatbot_integration.py # Chatbot integration tests
```