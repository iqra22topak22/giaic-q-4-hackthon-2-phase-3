# Implementation Plan: Todo AI Chatbot

**Branch**: `003-ai-chatbot-mcp` | **Date**: 2026-01-31 | **Spec**: @specs/ai-chatbot-mcp/spec.md
**Input**: Feature specification from `/specs/003-ai-chatbot-mcp/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a stateless AI-powered chatbot for managing todos using OpenAI Agents SDK and Model Context Protocol (MCP). The chatbot integrates with the existing authentication system and database while maintaining complete isolation from Phase II functionality.

## Technical Context

**Language/Version**: Python 3.11, TypeScript/JavaScript for frontend
**Primary Dependencies**: FastAPI, OpenAI Agents SDK, MCP SDK, SQLModel, Neon PostgreSQL, ChatKit
**Storage**: Neon Serverless PostgreSQL with new conversations/messages tables
**Testing**: pytest for backend, Jest for frontend
**Target Platform**: Web application with Next.js frontend and FastAPI backend
**Project Type**: Web application (frontend + backend + MCP server)
**Performance Goals**: <2000ms response time for chat interactions, handle 100 concurrent users
**Constraints**: <2000ms p95 latency for chat responses, <500MB memory usage, maintain 99.9% uptime for Phase II functionality
**Scale/Scope**: Support 10k users with persistent conversations

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Spec-Driven Development Compliance
- [x] Feature specification is complete and approved
- [x] All requirements are clearly defined with acceptance criteria
- [x] No implementation has begun without approved specs

### Agentic Workflow Compliance
- [x] Implementation plan uses defined agents and skills
- [x] No manual coding or ad-hoc decisions planned
- [x] Qwen CLI with Spec-Kit Plus agents will be used

### Phase Order Compliance
- [x] This plan follows after sp.constitution and sp.specify phases
- [x] Implementation will wait for sp.tasks approval
- [x] No phases will be skipped in the development process

### Security-First Architecture Compliance
- [x] Authentication and authorization flows are designed
- [x] JWT-based authentication is planned per constitution
- [x] User-based data isolation is addressed in design

### Technology Stack Compliance
- [x] Plan adheres to required technology stack (Next.js 16+, FastAPI, SQLModel, Neon PostgreSQL, Better Auth)
- [x] Monorepo structure is preserved in the implementation plan
- [x] Frontend-backend separation principles are followed

### Quality & Review Process Compliance
- [x] Test-first development approach is incorporated
- [x] Peer review process is planned for all changes
- [x] Automated linting and type-checking are included

## Project Structure

### Documentation (this feature)

```text
specs/003-ai-chatbot-mcp/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)
```text
backend/
├── src/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── task.py          # Existing from Phase II
│   │   ├── user.py          # Existing from Phase II
│   │   ├── conversation.py  # NEW: Conversation model
│   │   └── message.py       # NEW: Message model
│   ├── services/
│   │   ├── __init__.py
│   │   ├── task_service.py  # Existing from Phase II
│   │   ├── auth_service.py  # Existing from Phase II
│   │   ├── conversation_service.py  # NEW: Conversation operations
│   │   └── message_service.py       # NEW: Message operations
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py          # Existing from Phase II
│   │   ├── auth.py          # Existing from Phase II
│   │   ├── tasks.py         # Existing from Phase II
│   │   └── chat.py          # NEW: Chat endpoint
│   ├── mcp/
│   │   ├── __init__.py
│   │   ├── server.py        # NEW: MCP server
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── add_task.py
│   │   │   ├── list_tasks.py
│   │   │   ├── complete_task.py
│   │   │   ├── delete_task.py
│   │   │   └── update_task.py
│   │   └── middleware.py    # NEW: MCP middleware
│   ├── agents/
│   │   ├── __init__.py
│   │   └── todo_agent.py    # NEW: OpenAI agent wrapper
│   ├── utils/
│   │   ├── __init__.py
│   │   └── jwt_utils.py     # Existing from Phase II
│   └── main.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── contract/
└── requirements.txt

frontend/
├── src/
│   ├── components/
│   │   ├── TodoList/
│   │   ├── Auth/
│   │   └── Chat/
│   │       ├── ChatInterface.tsx    # NEW: ChatKit integration
│   │       ├── ChatMessage.tsx      # NEW: Message display
│   │       └── ChatInput.tsx        # NEW: Message input
│   ├── pages/
│   │   ├── index.tsx
│   │   ├── dashboard.tsx
│   │   └── chat.tsx                 # NEW: Chat page
│   ├── services/
│   │   ├── api.ts
│   │   ├── authService.ts
│   │   └── chatService.ts           # NEW: Chat API client
│   ├── hooks/
│   │   └── useAuth.ts
│   └── utils/
│       └── jwtUtils.ts
├── tests/
├── public/
└── package.json
```

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [None] | [No violations identified] | [N/A] |

---

## Phase 0 — Safety & Verification

### Step 1: Verify Phase II Stability
- **Purpose**: Ensure existing functionality remains intact before adding new features
- **Affected Area**: Entire application
- **Dependencies**: None
- **Validation Checklist**:
  - [ ] All existing tests pass
  - [ ] Manual testing of core functionality (login, task CRUD)
  - [ ] Database connections work as expected
  - [ ] Authentication flow works correctly

### Step 2: Confirm Authentication and JWT Flow
- **Purpose**: Verify JWT token handling works correctly for new chat endpoint
- **Affected Area**: Backend authentication, frontend auth service
- **Dependencies**: Phase II auth implementation
- **Validation Checklist**:
  - [ ] JWT tokens are properly issued by Better Auth
  - [ ] JWT tokens can be verified by backend
  - [ ] User ID can be extracted from JWT
  - [ ] Cross-user access is prevented

### Step 3: Confirm Database Connectivity
- **Purpose**: Ensure database connections work for new tables
- **Affected Area**: Backend database layer
- **Dependencies**: Neon PostgreSQL setup
- **Validation Checklist**:
  - [ ] Connection to Neon database established
  - [ ] Existing tables accessible
  - [ ] SQLModel ORM functioning correctly
  - [ ] Migration framework operational

### Step 4: Confirm Spec Completeness
- **Purpose**: Verify all specifications are complete and understood
- **Affected Area**: All specifications
- **Dependencies**: All spec files
- **Validation Checklist**:
  - [ ] Overview specification complete
  - [ ] Chatbot feature specification complete
  - [ ] API specification complete
  - [ ] MCP tools specification complete
  - [ ] Database specification complete

---

## Phase 1 — Database Preparation

### Step 5: Introduce `conversations` table
- **Purpose**: Create table to store conversation metadata
- **Affected Area**: Database schema, backend models
- **Dependencies**: Database connectivity confirmed
- **Validation Checklist**:
  - [ ] SQLModel model created for Conversation
  - [ ] Database migration script created
  - [ ] Migration tested in development environment
  - [ ] Indexes properly defined

### Step 6: Introduce `messages` table
- **Purpose**: Create table to store individual messages within conversations
- **Affected Area**: Database schema, backend models
- **Dependencies**: `conversations` table created
- **Validation Checklist**:
  - [ ] SQLModel model created for Message
  - [ ] Database migration script created
  - [ ] Foreign key relationship to conversations established
  - [ ] Indexes properly defined

### Step 7: Migration Safety Strategy
- **Purpose**: Ensure safe deployment of new database schema
- **Affected Area**: Database operations
- **Dependencies**: Both tables defined
- **Validation Checklist**:
  - [ ] Rollback migration script created
  - [ ] Migration tested in staging environment
  - [ ] No impact on existing `tasks` table verified
  - [ ] Backup strategy confirmed

### Step 8: No Impact on Existing Tables
- **Purpose**: Verify existing Phase II functionality unaffected
- **Affected Area**: Database operations
- **Dependencies**: Migration safety strategy
- **Validation Checklist**:
  - [ ] Existing `tasks` table unchanged
  - [ ] Existing queries still work
  - [ ] Performance benchmarks met
  - [ ] Data integrity maintained

---

## Phase 2 — MCP Server Foundation

### Step 9: MCP Server Initialization
- **Purpose**: Set up the Model Context Protocol server
- **Affected Area**: Backend MCP module
- **Dependencies**: Database preparation complete
- **Validation Checklist**:
  - [ ] MCP server module created
  - [ ] Server can start without errors
  - [ ] Configuration parameters defined
  - [ ] Logging and monitoring configured

### Step 10: Tool Registration
- **Purpose**: Register the required MCP tools without duplicating business logic
- **Affected Area**: Backend MCP tools
- **Dependencies**: MCP server initialized
- **Validation Checklist**:
  - [ ] `add_task` tool registered
  - [ ] `list_tasks` tool registered
  - [ ] `complete_task` tool registered
  - [ ] `delete_task` tool registered
  - [ ] `update_task` tool registered
  - [ ] Tools use existing service layer (no duplication)

### Step 11: Tool-Level Validation & Ownership Enforcement
- **Purpose**: Ensure each tool validates inputs and enforces user ownership
- **Affected Area**: Backend MCP tools
- **Dependencies**: Tools registered
- **Validation Checklist**:
  - [ ] All tools validate user_id parameter
  - [ ] All tools enforce user ownership of resources
  - [ ] Error handling implemented for all validation cases
  - [ ] Tests created for validation scenarios

---

## Phase 3 — Agent Layer (OpenAI Agents SDK)

### Step 12: Agent Definition
- **Purpose**: Create the OpenAI agent that will handle natural language processing
- **Affected Area**: Backend agents module
- **Dependencies**: MCP tools available
- **Validation Checklist**:
  - [ ] OpenAI agent initialized
  - [ ] Agent has appropriate instructions for task management
  - [ ] Agent can connect to MCP tools
  - [ ] Configuration parameters defined

### Step 13: Tool Binding
- **Purpose**: Connect the agent to the MCP tools
- **Affected Area**: Backend agents module
- **Dependencies**: Agent defined and tools available
- **Validation Checklist**:
  - [ ] Agent can call `add_task` tool
  - [ ] Agent can call `list_tasks` tool
  - [ ] Agent can call `complete_task` tool
  - [ ] Agent can call `delete_task` tool
  - [ ] Agent can call `update_task` tool
  - [ ] Tool calls properly authenticated with user_id

### Step 14: Agent Behavior Alignment with Specs
- **Purpose**: Ensure agent behaves according to specification
- **Affected Area**: Backend agents module
- **Dependencies**: Tool binding complete
- **Validation Checklist**:
  - [ ] Agent handles natural language commands as specified
  - [ ] Agent provides appropriate confirmation responses
  - [ ] Agent handles errors gracefully
  - [ ] Multi-turn conversation behavior works correctly

### Step 15: Error and Confirmation Handling
- **Purpose**: Implement proper error handling and user feedback
- **Affected Area**: Backend agents module
- **Dependencies**: Agent behavior aligned
- **Validation Checklist**:
  - [ ] Errors are caught and handled gracefully
  - [ ] User receives clear feedback for all actions
  - [ ] Invalid commands are handled appropriately
  - [ ] Authentication failures are properly managed

---

## Phase 4 — Chat API Endpoint

### Step 16: Stateless `/api/{user_id}/chat` endpoint
- **Purpose**: Create the main chat API endpoint that follows stateless architecture
- **Affected Area**: Backend API layer
- **Dependencies**: Agent layer complete
- **Validation Checklist**:
  - [ ] Endpoint accepts POST requests
  - [ ] Endpoint follows the 7-step process as specified
  - [ ] Request/response schemas match specification
  - [ ] Endpoint is stateless (no server-side session storage)

### Step 17: JWT Verification
- **Purpose**: Ensure all requests are properly authenticated
- **Affected Area**: Backend API layer
- **Dependencies**: Chat endpoint created
- **Validation Checklist**:
  - [ ] JWT token is verified for each request
  - [ ] User ID in JWT matches user_id in URL
  - [ ] 401 responses returned for invalid tokens
  - [ ] Authentication failures are logged appropriately

### Step 18: Conversation Loading & Persistence
- **Purpose**: Handle loading and saving conversation history
- **Affected Area**: Backend API layer, services
- **Dependencies**: JWT verification working
- **Validation Checklist**:
  - [ ] Conversation history loads correctly
  - [ ] New messages are saved to database
  - [ ] Assistant responses are persisted
  - [ ] Conversation state is maintained across requests

### Step 19: Agent Execution Flow
- **Purpose**: Integrate the agent into the API request flow
- **Affected Area**: Backend API layer
- **Dependencies**: Conversation persistence working
- **Validation Checklist**:
  - [ ] User message is passed to agent
  - [ ] Agent executes with appropriate tools
  - [ ] Tool calls are captured and returned
  - [ ] Agent response is returned to client

---

## Phase 5 — Frontend Chat Integration

### Step 20: ChatKit UI Integration
- **Purpose**: Integrate the ChatKit UI component into the frontend
- **Affected Area**: Frontend components
- **Dependencies**: Chat API endpoint complete
- **Validation Checklist**:
  - [ ] ChatKit component installed and configured
  - [ ] Component renders properly in chat page
  - [ ] Styling matches existing application
  - [ ] Responsive design implemented

### Step 21: JWT Attachment
- **Purpose**: Ensure JWT tokens are properly attached to chat requests
- **Affected Area**: Frontend services
- **Dependencies**: ChatKit UI integrated
- **Validation Checklist**:
  - [ ] JWT token is retrieved from auth context
  - [ ] Token is attached to Authorization header
  - [ ] Requests fail gracefully if token missing
  - [ ] Token refresh is handled appropriately

### Step 22: Conversation Continuity
- **Purpose**: Maintain conversation context across page refreshes
- **Affected Area**: Frontend components and services
- **Dependencies**: JWT attachment working
- **Validation Checklist**:
  - [ ] Conversation ID is preserved between messages
  - [ ] Conversation history persists across page refreshes
  - [ ] Multiple conversations can be managed
  - [ ] Conversation switching works properly

### Step 23: Error & Loading States
- **Purpose**: Provide appropriate UI feedback for various states
- **Affected Area**: Frontend components
- **Dependencies**: Conversation continuity working
- **Validation Checklist**:
  - [ ] Loading indicators shown during requests
  - [ ] Error messages displayed appropriately
  - [ ] Network failures handled gracefully
  - [ ] User receives feedback for all actions

---

## Phase 6 — End-to-End Validation

### Step 24: Multi-turn Conversations
- **Purpose**: Verify complex conversation flows work correctly
- **Affected Area**: Entire application
- **Dependencies**: Frontend integration complete
- **Validation Checklist**:
  - [ ] Users can have extended conversations
  - [ ] Context is maintained across turns
  - [ ] References to previous tasks work correctly
  - [ ] Conversation history is accurate

### Step 25: Tool Invocation Correctness
- **Purpose**: Verify all MCP tools are called correctly
- **Affected Area**: Backend MCP, agents, API
- **Dependencies**: Multi-turn conversations working
- **Validation Checklist**:
  - [ ] `add_task` creates tasks properly
  - [ ] `list_tasks` returns correct tasks
  - [ ] `complete_task` updates tasks properly
  - [ ] `delete_task` removes tasks properly
  - [ ] `update_task` modifies tasks properly
  - [ ] All operations respect user ownership

### Step 26: User Isolation Checks
- **Purpose**: Verify users cannot access each other's data
- **Affected Area**: Backend authentication, database queries
- **Dependencies**: Tool invocation working
- **Validation Checklist**:
  - [ ] Users can only see their own tasks
  - [ ] Users can only see their own conversations
  - [ ] Attempting to access other users' data fails
  - [ ] User ID validation is enforced at all levels

### Step 27: Server Restart Resilience
- **Purpose**: Verify conversation persistence survives server restarts
- **Affected Area**: Database, frontend
- **Dependencies**: User isolation verified
- **Validation Checklist**:
  - [ ] Conversations persist after server restart
  - [ ] Messages remain accessible
  - [ ] No data loss occurs during restart
  - [ ] Application recovers gracefully

---

## Risk & Safety Documentation

### Potential Regression Risks
- Database migration affecting existing `tasks` table
- Authentication changes breaking existing flows
- Dependency conflicts between new and existing packages
- Performance degradation from new functionality

### Phase II Protection Strategy
- Database migrations will be tested in isolation
- Existing tests will be run before and after each phase
- Feature flags will isolate new functionality until complete
- Rollback procedures will be documented and tested

### Rollback Strategy
- Database: Use migration rollback scripts to revert schema changes
- Backend: Remove new endpoints and revert to previous version
- Frontend: Comment out or disable new UI components
- MCP/Agent: Stop MCP server and remove agent integration

### Early Validation Points
- Phase 0: All existing functionality verified working
- Phase 1: Database schema changes validated without affecting existing tables
- Phase 4: API endpoint tested in isolation before frontend integration
- Phase 5: Frontend integration tested with mock backend before live integration