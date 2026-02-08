<!--
Sync Impact Report:
- Version change: 2.0.0 → 2.1.0
- Modified principles: Added Chat Flow Constitution, Frontend (ChatKit) Constitution, Error Prevention Guarantees, Success Criteria
- Added sections: XIII. Chat Flow Constitution, XIV. Frontend (ChatKit) Constitution, XV. Error Prevention Guarantees, XVI. Success Criteria
- Templates requiring updates: ✅ Updated (all templates checked against new principles)
- Follow-up TODOs: None
-->
# Todo Web Application Phase III Constitution

## Core Principles

### I. Spec-Driven Development (NON-NEGOTIABLE)
Spec-Kit Plus methodology is mandatory: Specifications are the single source of truth for all development. No implementation may begin without approved, complete specifications. All features must be defined with clear requirements, acceptance criteria, and testable scenarios before any code is written. This applies to both Phase II and Phase III components.

### II. Agentic Workflow (NON-NEGOTIABLE)
All development work must be performed through defined agents and skills. No manual coding or ad-hoc decisions are allowed. The Qwen CLI with Spec-Kit Plus agents (auth-security-agent, backend-api-agent, frontend-todo-agent, orchestrator-agent, spec-analyst) must be used for all implementation tasks.

### III. Strict Phase Order (NON-NEGOTIABLE)
Development phases must be followed in strict sequence without skipping: sp.constitution → sp.specify → sp.plan → sp.tasks → sp.implement. Each phase must be completed and approved before proceeding to the next. Implementation is forbidden before sp.tasks approval.

### IV. Security-First Architecture
Security requirements take precedence over feature implementation. All authentication and authorization flows must be designed and validated before other functionality. JWT-based authentication with proper token validation and user-based data isolation are mandatory for all endpoints. This applies to both existing Phase II endpoints and new Phase III chatbot endpoints.

### V. Frontend-Backend Separation
Clear separation of concerns between frontend and backend: Frontend handles UI and user interactions only; Backend enforces all authorization and data validation. API contracts must be clearly defined and adhered to by both sides.

### VI. Test-First Development
All code must be developed with tests written first. Unit tests, integration tests, and end-to-end tests must be created as part of the development process. Code without adequate test coverage will not be accepted.

### VII. Phase II Protection Rules (NON-NEGOTIABLE)
Phase II code is considered stable, correct, and production-ready. NO changes, refactors, renames, or behavior changes are allowed in Phase II unless explicitly required for Phase III integration. This means:
- ❌ Do NOT modify existing REST endpoints
- ❌ Do NOT change database schema of `tasks`
- ❌ Do NOT alter Better Auth logic
- ❌ Do NOT break JWT-based user isolation
- ❌ Do NOT introduce shared in-memory state

All existing Phase II functionality must continue working exactly as before.

### VIII. Authentication & Security Constitution for AI Chatbot
- All chatbot requests require a valid JWT token
- JWT is issued by Better Auth on the frontend
- JWT is verified by FastAPI backend
- User identity MUST be derived from JWT, not from client input
- `user_id` in MCP tools MUST match authenticated JWT user
- Cross-user data access is strictly forbidden

Unauthorized requests must return **401 Unauthorized**.

### IX. Stateless Architecture Rules (NON-NEGOTIABLE)
- Backend must remain **100% stateless**
- No global variables
- No in-memory session storage
- Conversation state MUST be persisted in the database
- Each `/api/{user_id}/chat` request is independent

Allowed persistent state:
- conversations table
- messages table
- tasks table (already exists from Phase II)

### X. MCP Server Constitution
#### X.1 MCP Role
- MCP server exposes task operations as tools
- MCP tools are stateless
- MCP tools ONLY interact with database
- MCP tools NEVER call OpenAI directly

#### X.2 Required MCP Tools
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

### XI. Agent Constitution (OpenAI Agents SDK)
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

### XII. Spec-Kit Structure Rules for Phase III
All Phase III work MUST be spec-driven.

Required spec files:
- `/specs/overview.md` (updated for Phase III)
- `/specs/features/chatbot.md`
- `/specs/api/chat-endpoint.md`
- `/specs/mcp/tools.md`
- `/specs/database/conversations.md`

Claude Code MUST reference specs using:
- `@specs/...`

### XIII. Chat Flow Constitution
Each `/api/{user_id}/chat` request MUST follow this exact order:

1. Verify JWT
2. Load conversation history from DB (if exists)
3. Store incoming user message
4. Build agent message array (history + new message)
5. Run agent with MCP tools
6. Persist assistant response
7. Return response + tool calls

No step may be skipped.

### XIV. Frontend (ChatKit) Constitution
- Chat UI is built using OpenAI ChatKit
- Frontend only talks to `/api/{user_id}/chat`
- Frontend NEVER calls MCP directly
- JWT token must be attached to every request
- Conversation ID is preserved between messages

### XV. Error Prevention Guarantees
Claude Code MUST:
- Validate assumptions against specs
- Avoid speculative refactors
- Preserve backward compatibility
- Prefer additive changes over modifications
- Stop and report if a requirement conflicts with Phase II

### XVI. Success Criteria
Phase III is considered successful ONLY if:
- Phase II app works with zero regressions
- Chatbot can manage tasks via natural language
- Conversations persist across server restarts
- User isolation is enforced everywhere
- MCP tools are the only mutation layer

## Additional Constraints

### Technology Stack Requirements (Phase II & III)
- Frontend: Next.js 16+ (App Router), TypeScript, Tailwind CSS
- Backend: Python FastAPI
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- Authentication: Better Auth (Frontend) + JWT (Backend)
- AI Integration: OpenAI Agents SDK, Official MCP SDK
- UI: ChatKit for chat interface
- Monorepo structure must be preserved throughout development

### Authentication & Security Requirements (Phase II & III)
- All API endpoints (existing and new) require a valid JWT token
- JWT tokens are issued by Better Auth on the frontend
- Backend must verify JWT signature and expiry using a shared secret
- user_id must be extracted from the JWT token only (never from request body, query params, or URL)
- All task operations must be filtered by the authenticated user's ID
- Requests without valid JWT must return 401 Unauthorized
- Cross-user data access is strictly forbidden
- All chatbot requests must validate JWT and enforce user isolation

### API Behavior Standards (Phase II & III)
- RESTful API conventions must be followed
- All endpoints must be stateless
- Responses must only include data belonging to the authenticated user
- Proper HTTP status codes must be returned for all responses
- API responses must follow consistent structure
- New chat endpoint: `/api/{user_id}/chat` must follow the exact flow specified in the constitution

## Development Workflow

### Quality & Review Process
- If specs are missing, unclear, or conflicting, implementation must be blocked
- Security correctness has higher priority than feature completeness
- Agents are allowed to request spec updates before proceeding
- All code must pass through automated linting and type-checking
- Peer review is required before merging any changes

### Implementation Guidelines
- Frontend: JWT token must be attached to every API request via Authorization header
- Frontend: API calls must go through a centralized API client
- Frontend: Chat UI is built using OpenAI ChatKit
- Frontend: Frontend only talks to `/api/{user_id}/chat`
- Frontend: Frontend NEVER calls MCP directly
- Backend: SQLModel must be used for all database interactions
- Backend: Environment variables must be used for secrets and configuration
- No direct fetch in frontend components; all API calls must go through centralized client
- MCP server: Exposes only the required tools as specified
- Agent: Uses only MCP tools for database operations
- Chat flow: Follows the exact 7-step process specified in the constitution

## Governance

This constitution supersedes all other development practices for Phase III of the Todo Web Application. All development activities must verify compliance with these principles. Any complexity must be justified against these principles. All pull requests and code reviews must verify constitutional compliance. This constitution is immutable for the remainder of Phase III and any amendments require explicit documentation, approval, and migration planning.

**Version**: 2.1.0 | **Ratified**: 2026-01-07 | **Last Amended**: 2026-01-31