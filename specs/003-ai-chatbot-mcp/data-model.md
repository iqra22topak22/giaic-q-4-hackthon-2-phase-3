# Data Model: Todo AI Chatbot

**Feature**: 003-ai-chatbot-mcp
**Date**: 2026-01-31

## Overview

This document defines the data models for the new entities introduced in Phase III: Todo AI Chatbot. These models extend the existing Phase II data model without modifying existing structures.

## Entity: Conversation

### Fields
- `id` (INTEGER, PRIMARY KEY, AUTO_INCREMENT): Unique identifier for the conversation
- `user_id` (VARCHAR(255), NOT NULL, INDEX): ID of the user who owns this conversation (matches JWT user_id)
- `title` (VARCHAR(255), NOT NULL): Auto-generated title based on first user message or topic
- `created_at` (TIMESTAMP, NOT NULL, DEFAULT CURRENT_TIMESTAMP): When the conversation was initiated
- `updated_at` (TIMESTAMP, NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP): When the conversation was last modified
- `metadata` (JSON, NULL): Additional conversation metadata (settings, preferences, etc.)

### Relationships
- Links to users through the user_id field (though no explicit foreign key to maintain flexibility)
- One-to-many relationship with messages table (one conversation to many messages)

### Validation Rules
- user_id must match an existing authenticated user
- title must be 1-255 characters
- metadata must be valid JSON if provided

### State Transitions
- Created when a new conversation is initiated
- Updated when new messages are added to the conversation
- Deleted when the user chooses to delete the conversation

## Entity: Message

### Fields
- `id` (INTEGER, PRIMARY KEY, AUTO_INCREMENT): Unique identifier for the message
- `conversation_id` (INTEGER, NOT NULL, INDEX, FOREIGN KEY): ID of the parent conversation
- `role` (ENUM('user', 'assistant', 'system'), NOT NULL): Who sent the message (user, AI assistant, or system)
- `content` (TEXT, NOT NULL): The actual message content
- `timestamp` (TIMESTAMP, NOT NULL, DEFAULT CURRENT_TIMESTAMP): When the message was created
- `metadata` (JSON, NULL): Additional message metadata (tokens used, model info, etc.)
- `tool_calls` (JSON, NULL): Serialized tool calls made during this message's processing

### Relationships
- Belongs to one conversation via conversation_id foreign key
- Enforced referential integrity with CASCADE DELETE (messages deleted when conversation is deleted)

### Validation Rules
- conversation_id must correspond to an existing conversation
- role must be one of 'user', 'assistant', or 'system'
- content must not be empty
- metadata must be valid JSON if provided
- tool_calls must be valid JSON if provided

### State Transitions
- Created when a new message is added to a conversation
- Never updated after creation (immutable message history)
- Deleted when the parent conversation is deleted

## Entity Relationships

### Conversation ↔ Message
- One-to-Many relationship
- A conversation can have many messages
- Messages belong to exactly one conversation
- When a conversation is deleted, all associated messages are also deleted (CASCADE DELETE)

## Database Constraints

### Indexes
- conversations.id: Primary index
- conversations.user_id: Index for efficient user-based queries
- conversations.(user_id, created_at): Composite index for chronological retrieval
- messages.id: Primary index
- messages.conversation_id: Index for efficient conversation-based queries
- messages.(conversation_id, timestamp): Composite index for chronological ordering within conversations

### Foreign Keys
- messages.conversation_id references conversations.id with CASCADE DELETE

## Security Considerations

### Data Isolation
- All queries must filter by user_id to enforce user isolation
- Users can only access conversations where user_id matches their authenticated user_id
- Access is enforced through JOIN with conversations table filtered by user_id

### Audit Trail
- Timestamps on all records provide an audit trail of when conversations and messages were created
- User_id association ensures accountability for all chat interactions