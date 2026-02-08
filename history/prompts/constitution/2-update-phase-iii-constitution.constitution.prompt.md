---
id: 2
title: Update Phase III Constitution
stage: constitution
date: 2026-01-31
surface: agent
model: Qwen
feature: todo-ai-chatbot
branch: main
user: user
command: /sp.constitution
labels:
  - constitution
  - phase-iii
  - ai-chatbot
  - mcp
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests: []
outcome: Updated project constitution to include all Phase III requirements for the AI chatbot
evaluation: Successfully incorporated all required principles and constraints for Phase III
---

# Update Phase III Constitution

## User Input

```
/sp.constitution # SP-CONSTITUTION: Phase III – Todo AI Chatbot (MCP + Agents)

## 1. PROJECT CONTEXT (READ-ONLY)
This repository already contains a fully working **Phase II Todo Full-Stack Web Application** with:
- Next.js App Router frontend
- FastAPI backend
- SQLModel ORM
- Neon Serverless PostgreSQL
- Better Auth authentication
- REST API endpoints secured via JWT

⚠️ **IMPORTANT RULE**
Phase II code is considered **stable, correct, and production-ready**.
NO changes, refactors, renames, or behavior changes are allowed in Phase II unless explicitly required for Phase III integration.

---

## 2. SCOPE OF PHASE III
Phase III introduces a **stateless AI-powered chatbot** for managing todos using:
- OpenAI Agents SDK
- Official MCP SDK
- ChatKit UI
- Existing database and authentication

Phase III is an **extension**, not a rewrite.

---

## 3. IMMUTABLE CONSTRAINTS (MUST NEVER BE VIOLATED)

### 3.1 Phase II Protection Rules
- ❌ Do NOT modify existing REST endpoints
- ❌ Do NOT change database schema of `tasks`
- ❌ Do NOT alter Better Auth logic
- ❌ Do NOT break JWT-based user isolation
- ❌ Do NOT introduce shared in-memory state

All existing Phase II functionality must continue working exactly as before.

---

## 4. AUTHENTICATION & SECURITY CONSTITUTION

- All chatbot requests require a valid JWT token
- JWT is issued by Better Auth on the frontend
- JWT is verified by FastAPI backend
- User identity MUST be derived from JWT, not from client input
- `user_id` in MCP tools MUST match authenticated JWT user
- Cross-user data access is strictly forbidden

Unauthorized requests must return **401 Unauthorized**.

---

## 5. STATELESS ARCHITECTURE RULES

- Backend must remain **100% stateless**
- No global variables
- No in-memory session storage
- Conversation state MUST be persisted in the database
- Each `/api/{user_id}/chat` request is independent

Allowed persistent state:
- conversations table
- messages table
- tasks table (already exists)

---

## 6. MCP SERVER CONSTITUTION

### 6.1 MCP Role
- MCP server exposes task operations as tools
- MCP tools are stateless
- MCP tools ONLY interact with database
- MCP tools NEVER call OpenAI directly

### 6.2 Required MCP Tools
The MCP server MUST expose exactly these tools:
- `add_task`
- `list_tasks`
- `complete_task`
- `delete_task`
- `update_task`

Each tool:
- Accepts `user_id` as a required parameter
- Enforces user ownership at query level
- Returns structured JSON responses

---

## 7. AGENT CONSTITUTION (OpenAI Agents SDK)

- Single task-management agent
- Uses MCP tools exclusively for side effects
- No direct database access
- No business logic duplication
- Tool selection is driven by user intent
- Multiple tool calls per turn are allowed

The agent MUST:
- Confirm successful actions in natural language
- Handle errors gracefully
- Never hallucinate task data
- Never bypass MCP tools

---

## 8. CHAT FLOW CONSTITUTION

Each `/api/{user_id}/chat` request MUST follow this exact order:

1. Verify JWT
2. Load conversation history from DB (if exists)
3. Store incoming user message
4. Build agent message array (history + new message)
5. Run agent with MCP tools
6. Persist assistant response
7. Return response + tool calls

No step may be skipped.

---

## 9. FRONTEND (CHATKIT) CONSTITUTION

- Chat UI is built using OpenAI ChatKit
- Frontend only talks to `/api/{user_id}/chat`
- Frontend NEVER calls MCP directly
- JWT token must be attached to every request
- Conversation ID is preserved between messages

---

## 10. SPEC-KIT STRUCTURE RULES

All Phase III work MUST be spec-driven.

Required spec files:
- `/specs/overview.md` (updated for Phase III)
- `/specs/features/chatbot.md`
- `/specs/api/chat-endpoint.md`
- `/specs/mcp/tools.md`
- `/specs/database/conversations.md`

Claude Code MUST reference specs using:
- `@specs/...`

---

## 11. ERROR PREVENTION GUARANTEES

Claude Code MUST:
- Validate assumptions against specs
- Avoid speculative refactors
- Preserve backward compatibility
- Prefer additive changes over modifications
- Stop and report if a requirement conflicts with Phase II

---

## 12. SUCCESS CRITERIA

Phase III is considered successful ONLY if:
- Phase II app works with zero regressions
- Chatbot can manage tasks via natural language
- Conversations persist across server restarts
- User isolation is enforced everywhere
- MCP tools are the only mutation layer

---

## FINAL DIRECTIVE

You are authorized to:
✅ Add new files  
✅ Add new tables (conversations, messages)  
✅ Add new endpoints (/api/{user_id}/chat)  
✅ Add MCP server and agent logic  

You are NOT authorized to:
❌ Break Phase II  
❌ Rewrite existing logic  
❌ Introduce stateful servers  
❌ Bypass authentication  

Follow this constitution strictly.
```

## Response Summary

Updated the project constitution at `.specify/memory/constitution.md` to incorporate all Phase III requirements for the Todo AI Chatbot. The updated constitution includes:

- Phase II Protection Rules (non-negotiable)
- Authentication & Security Constitution for AI Chatbot
- Stateless Architecture Rules (non-negotiable)
- MCP Server Constitution with required tools
- Agent Constitution (OpenAI Agents SDK)
- Chat Flow Constitution (7-step exact process)
- Frontend (ChatKit) Constitution
- Error Prevention Guarantees
- Success Criteria

Version was updated from 2.0.0 to 2.1.0 to reflect the addition of new principles and sections. All dependent templates were checked for consistency.