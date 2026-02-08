# Chat API Contract: Todo AI Assistant

**Feature**: 003-ai-chatbot-mcp
**Date**: 2026-01-31

## Overview

This document defines the API contract for the chat endpoint of the Todo AI Chatbot. It specifies the interface between the frontend and backend for natural language task management.

## Endpoint Definition

### Path
`POST /api/{user_id}/chat`

### Purpose
Processes natural language requests from users and returns AI-generated responses with task management capabilities.

## Request Schema

### Headers
```
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json
```

### Path Parameters
- `{user_id}` (string, required): The authenticated user's unique identifier extracted from the JWT token. Must match the user ID in the JWT.

### Request Body
```json
{
  "message": "string",
  "conversation_id": "string | null",
  "metadata": {
    "timestamp": "string",
    "client_info": "string"
  }
}
```

#### Fields
- `message` (string, required): The natural language input from the user
- `conversation_id` (string, optional): UUID identifying the conversation thread. If null or invalid, a new conversation is initiated.
- `metadata` (object, optional): Additional contextual information

## Response Schema

### Success Response (200 OK)
```json
{
  "conversation_id": "string",
  "response": "string",
  "tool_calls": [
    {
      "tool_name": "string",
      "parameters": {},
      "result": {}
    }
  ],
  "timestamp": "string"
}
```

#### Fields
- `conversation_id` (string): UUID identifying the conversation thread
- `response` (string): The AI-generated natural language response
- `tool_calls` (array): List of MCP tools called during processing with their results
- `timestamp` (string): ISO-8601 timestamp of the response

### Error Responses

#### 401 Unauthorized
```json
{
  "error": "Unauthorized",
  "message": "Invalid or expired JWT token"
}
```

#### 403 Forbidden
```json
{
  "error": "Forbidden",
  "message": "Access denied: user_id in path does not match JWT user_id"
}
```

#### 404 Not Found
```json
{
  "error": "Not Found",
  "message": "Conversation not found"
}
```

#### 500 Internal Server Error
```json
{
  "error": "Internal Server Error",
  "message": "An unexpected error occurred during processing"
}
```

## Authentication Requirements

### JWT Token Validation
- The request must include a valid JWT token in the Authorization header
- The token must be properly formatted with "Bearer " prefix
- The token must not be expired
- The token signature must be valid according to the shared secret

### User Identity Verification
- The `user_id` in the URL path must match the user ID extracted from the JWT token
- The system must derive user identity exclusively from the JWT, never from request body or URL parameters
- Cross-user data access is strictly forbidden

## Conversation Lifecycle Rules

### New Conversation Initiation
- If `conversation_id` is null or invalid, a new conversation record is created
- The conversation is associated with the authenticated user
- Initial conversation metadata is recorded

### Existing Conversation Continuation
- If `conversation_id` is valid, the system retrieves the conversation history
- Previous messages are loaded to provide context to the AI agent
- New messages are appended to the existing conversation

### Conversation Persistence
- Each request results in the conversation being saved to the database
- Conversation state is never stored in memory
- All conversation data is encrypted at rest

## Stateless Request Cycle

### Processing Steps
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

### Independence Requirement
- Each request is processed independently of others
- No server-side session state is maintained between requests
- The system can be scaled horizontally without shared state concerns

## Error Response Codes

### 401 Unauthorized
- Trigger: Missing, invalid, or expired JWT token
- Action: Return error message, do not process request
- Logging: Log attempted access with IP and timestamp

### 403 Forbidden
- Trigger: Mismatch between URL user_id and JWT user_id
- Action: Return error message, do not process request
- Logging: Log attempted cross-user access

### 404 Not Found
- Trigger: Invalid or non-existent conversation_id
- Action: Treat as new conversation or return error based on implementation
- Logging: Log the invalid conversation_id attempt

### 500 Internal Server Error
- Trigger: Unexpected system errors during processing
- Action: Return generic error message, log details internally
- Logging: Detailed error logging for debugging