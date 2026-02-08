# Quickstart Guide: Todo AI Chatbot

**Feature**: 003-ai-chatbot-mcp
**Date**: 2026-01-31

## Overview

This guide provides a quick introduction to setting up and running the Todo AI Chatbot feature. It assumes you have the Phase II Todo application already running.

## Prerequisites

Before getting started, ensure you have:

- Python 3.11+ installed
- Node.js 18+ installed
- Access to Neon Serverless PostgreSQL database
- Better Auth configured for authentication
- OpenAI API key
- MCP SDK installed

## Environment Setup

### Backend Configuration

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   
   If requirements.txt doesn't include the new dependencies for the AI chatbot, install them separately:
   ```bash
   pip install openai python-mcp-sdk
   ```

3. Set up environment variables in a `.env` file:
   ```env
   DATABASE_URL=your_neon_database_url
   JWT_SECRET=your_jwt_secret
   OPENAI_API_KEY=your_openai_api_key
   MCP_SERVER_PORT=8001
   ```

### Frontend Configuration

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install JavaScript dependencies:
   ```bash
   npm install
   ```
   
   If package.json doesn't include ChatKit, install it:
   ```bash
   npm install @openai/chatkit
   ```

3. Ensure your frontend environment is configured to connect to the backend API.

## Running the Application

### 1. Start the MCP Server

First, start the Model Context Protocol server that will handle the AI tools:

```bash
cd backend
python -m src.mcp.server
```

The MCP server will start on port 8001 (or as configured in your environment).

### 2. Start the Main Backend Server

In a separate terminal, start the main backend server:

```bash
cd backend
python -m uvicorn src.main:app --reload --port 8000
```

### 3. Start the Frontend

In another terminal, start the frontend:

```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:3000`.

## Testing the Chatbot

1. Open your browser and navigate to `http://localhost:3000`
2. Log in with your credentials
3. Navigate to the chat interface (usually at `/chat`)
4. Try interacting with the AI chatbot using natural language commands:
   - "Add a task to buy groceries"
   - "Show me my tasks"
   - "Mark the first task as complete"
   - "Delete the meeting task"

## API Endpoints

The chatbot functionality is exposed through the following endpoint:

- `POST /api/{user_id}/chat` - Process natural language requests and return AI responses

Authentication is required for all endpoints using JWT tokens issued by Better Auth.

## Database Migrations

If this is the first time running the AI chatbot feature, you'll need to run the database migrations to create the new tables:

```bash
cd backend
python -m src.database.migrate
```

This will create the `conversations` and `messages` tables without affecting existing Phase II tables.

## Troubleshooting

### Common Issues

1. **MCP Server Not Starting**: Ensure all required dependencies are installed and the port is available.

2. **Authentication Errors**: Verify that JWT tokens are being properly issued and validated.

3. **Database Connection Issues**: Check that your DATABASE_URL is correctly configured and accessible.

4. **AI Agent Not Responding**: Verify that your OpenAI API key is valid and has sufficient quota.

### Verification Steps

1. Confirm Phase II functionality still works (login, task management)
2. Check that new database tables were created
3. Verify that the MCP server is running and accessible
4. Test that the chat API endpoint returns responses
5. Ensure user isolation is working correctly