---

description: "Task list for Backend API for Todo Web Application"
---

# Tasks: Backend API for Todo Web Application

**Input**: Design documents from `/specs/[002-backend-todo-api]/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`
- Paths shown below assume web app structure - adjust based on plan.md structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create backend project structure in backend/
- [X] T002 Initialize Python 3.11 project with FastAPI dependencies in backend/requirements.txt
- [X] T003 [P] Configure linting and formatting tools (black, ruff) in backend/pyproject.toml

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Setup database schema and migrations framework with SQLModel in backend/app/database.py
- [X] T005 [P] Implement JWT-based authentication/authorization framework with Better Auth in backend/app/auth.py
- [X] T006 [P] Setup API routing and middleware structure with FastAPI in backend/main.py
- [X] T007 Create base models/entities that all stories depend on in backend/app/models/task.py
- [X] T008 Configure error handling and logging infrastructure in backend/app/utils/error_handlers.py
- [X] T009 Setup environment configuration management in backend/app/config.py
- [X] T010 Setup Neon Serverless PostgreSQL connection in backend/app/database.py
- [X] T011 Implement user-based data isolation with user_id extraction from JWT in backend/app/auth.py
- [X] T012 Create API response schemas in backend/app/schemas/task.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Secure Task Management (Priority: P1) 🎯 MVP

**Goal**: As a registered user of the Todo application, I want to securely create, read, update, and delete my tasks through a backend API so that my data is persisted and accessible only to me.

**Independent Test**: Can be fully tested by authenticating with a security token and performing CRUD operations on tasks, ensuring that only the authenticated user's tasks are accessible.

### Implementation for User Story 1

- [X] T013 [P] [US1] Create Task model in backend/app/models/task.py
- [X] T014 [P] [US1] Create TaskCreate, TaskUpdate, TaskResponse schemas in backend/app/schemas/task.py
- [X] T015 [US1] Implement TaskService in backend/app/services/task_service.py (depends on T013, T014)
- [X] T016 [US1] Implement GET /api/{user_id}/tasks endpoint in backend/app/api/v1/tasks.py
- [X] T017 [US1] Implement POST /api/{user_id}/tasks endpoint in backend/app/api/v1/tasks.py
- [X] T018 [US1] Implement GET /api/{user_id}/tasks/{id} endpoint in backend/app/api/v1/tasks.py
- [X] T019 [US1] Implement PUT /api/{user_id}/tasks/{id} endpoint in backend/app/api/v1/tasks.py
- [X] T020 [US1] Implement DELETE /api/{user_id}/tasks/{id} endpoint in backend/app/api/v1/tasks.py
- [X] T021 [US1] Add validation and error handling for User Story 1 endpoints
- [X] T022 [US1] Add logging for task operations

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Authentication Verification (Priority: P1)

**Goal**: As a system administrator, I want the backend to verify security tokens issued by the authentication system so that unauthorized access to user data is prevented.

**Independent Test**: Can be tested by sending requests with valid security tokens, invalid tokens, expired tokens, and no tokens to verify the correct responses are returned.

### Implementation for User Story 2

- [X] T023 [P] [US2] Enhance JWT token verification utility in backend/app/auth.py
- [X] T024 [US2] Implement authentication dependency for protected endpoints in backend/app/auth.py
- [X] T025 [US2] Add unauthorized access error handling for invalid/missing tokens
- [X] T026 [US2] Implement token expiration validation
- [X] T027 [US2] Add authentication checks to all task endpoints from User Story 1

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Task Completion Toggle (Priority: P2)

**Goal**: As a user of the Todo application, I want to be able to mark my tasks as complete or incomplete so that I can track my progress.

**Independent Test**: Can be tested by creating a task, then toggling its completion status through the appropriate interface, ensuring the change is persisted in the system.

### Implementation for User Story 3

- [X] T028 [P] [US3] Add PATCH /api/{user_id}/tasks/{id}/complete endpoint in backend/app/api/v1/tasks.py
- [X] T029 [US3] Implement toggle completion logic in TaskService in backend/app/services/task_service.py
- [X] T030 [US3] Add validation for completion toggle endpoint
- [X] T031 [US3] Add logging for completion toggle operations

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T032 [P] Documentation updates in backend/docs/
- [X] T033 Code cleanup and refactoring
- [ ] T034 Performance optimization across all stories
- [ ] T035 [P] Additional unit tests in backend/tests/unit/
- [ ] T036 Security hardening
- [X] T037 Run quickstart.md validation

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all models for User Story 1 together:
Task: "Create Task model in backend/app/models/task.py"
Task: "Create TaskCreate, TaskUpdate, TaskResponse schemas in backend/app/schemas/task.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence