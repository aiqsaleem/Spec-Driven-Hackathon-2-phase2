---
description: "Implementation tasks for AI Chatbot with MCP Agent Architecture"
---

# Tasks: AI Chatbot with MCP Agent Architecture

**Input**: Design documents from `/specs/004-mcp-chatbot/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Not explicitly requested in specification - tests omitted per template guidelines

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

This is a web application with:
- Backend: `backend/src/`
- Frontend: `frontend/src/`
- Database migrations: `backend/alembic/versions/`

---

## Phase 1: Setup (Database Schema)

**Purpose**: Create database tables for conversation persistence

- [ ] T001 Create Alembic migration script for conversations, messages, and tool_calls tables in backend/alembic/versions/009_add_conversation_tables.py
- [ ] T002 [P] Create Conversation model in backend/src/models/conversation.py
- [ ] T003 [P] Create Message model in backend/src/models/message.py
- [ ] T004 [P] Create ToolCall model in backend/src/models/tool_call.py
- [ ] T005 Run Alembic migration to create tables in database

---

## Phase 2: Foundational (MCP Server & Agent Infrastructure)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T006 Install required dependencies (openai-agents, fastmcp) in backend/requirements.txt or pyproject.toml
- [ ] T007 Create MCP server initialization in backend/src/mcp/server.py with FastMCP and database lifespan management
- [ ] T008 Create agent configuration in backend/src/agent/config.py with OpenAI Agents SDK setup
- [ ] T009 Create agent orchestrator in backend/src/agent/orchestrator.py with conversation history reconstruction and agent execution logic
- [ ] T010 Create database helper functions for conversation management in backend/src/core/conversation_helpers.py (get_next_sequence_number, get_conversation_history)
- [ ] T011 Create MCP tools directory structure backend/src/mcp/tools/ with __init__.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Natural Language Task Creation (Priority: P1) 🎯 MVP

**Goal**: Enable users to create tasks through natural language conversation with AI agent

**Independent Test**: Authenticate a user, send "Add task: buy groceries" via chat interface, verify task appears in database with correct user_id and agent responds with confirmation

### Implementation for User Story 1

- [ ] T012 [P] [US1] Create add_task MCP tool in backend/src/mcp/tools/add_task.py with TokenClaim user isolation
- [ ] T013 [P] [US1] Register add_task tool with MCP server in backend/src/mcp/server.py
- [ ] T014 [US1] Create chat API endpoint POST /api/chat in backend/src/api/chat.py with JWT validation, conversation persistence, and agent invocation
- [ ] T015 [US1] Register chat router in backend/src/main.py
- [ ] T016 [P] [US1] Create chat API client in frontend/src/lib/api/chat.ts with JWT token handling
- [ ] T017 [P] [US1] Create ChatMessage component in frontend/src/components/chat/ChatMessage.tsx for rendering user/assistant messages
- [ ] T018 [P] [US1] Create MessageList component in frontend/src/components/chat/MessageList.tsx with auto-scroll
- [ ] T019 [US1] Create ChatInterface component in frontend/src/components/chat/ChatInterface.tsx with state management and API integration
- [ ] T020 [US1] Create chat page in frontend/src/app/(protected)/chat/page.tsx integrating ChatInterface component
- [ ] T021 [US1] Add navigation link to chat page in frontend dashboard/layout

**Checkpoint**: At this point, User Story 1 should be fully functional - users can create tasks via natural language

---

## Phase 4: User Story 2 - Task Listing and Status Updates (Priority: P2)

**Goal**: Enable users to view their tasks and mark them as complete through conversation

**Independent Test**: Pre-populate tasks for a user, send "What are my tasks?" and "Complete the first task" via chat, verify correct tasks returned and status changes persist

### Implementation for User Story 2

- [ ] T022 [P] [US2] Create list_tasks MCP tool in backend/src/mcp/tools/list_tasks.py with TokenClaim user isolation
- [ ] T023 [P] [US2] Create complete_task MCP tool in backend/src/mcp/tools/complete_task.py with TokenClaim user isolation
- [ ] T024 [US2] Register list_tasks and complete_task tools with MCP server in backend/src/mcp/server.py
- [ ] T025 [US2] Update agent system prompt in backend/src/agent/config.py to handle list and completion requests
- [ ] T026 [P] [US2] Create ToolCallDisplay component in frontend/src/components/chat/ToolCallDisplay.tsx for expandable tool call visualization
- [ ] T027 [US2] Integrate ToolCallDisplay into ChatMessage component in frontend/src/components/chat/ChatMessage.tsx

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Task Editing and Deletion (Priority: P3)

**Goal**: Enable users to update task details and delete tasks through conversation

**Independent Test**: Create a task, send "Update task to new title" and "Delete task" commands via chat, verify changes persist in database

### Implementation for User Story 3

- [ ] T028 [P] [US3] Create update_task MCP tool in backend/src/mcp/tools/update_task.py with TokenClaim user isolation
- [ ] T029 [P] [US3] Create delete_task MCP tool in backend/src/mcp/tools/delete_task.py with TokenClaim user isolation
- [ ] T030 [US3] Register update_task and delete_task tools with MCP server in backend/src/mcp/server.py
- [ ] T031 [US3] Update agent system prompt in backend/src/agent/config.py to handle update and delete requests

**Checkpoint**: All CRUD operations for tasks should now work through natural language

---

## Phase 6: User Story 4 - Conversation Persistence and Resumption (Priority: P4)

**Goal**: Validate stateless architecture - conversations persist across server restarts and browser sessions

**Independent Test**: Have a conversation, restart backend server, reload chat page, verify previous messages display correctly and conversation continues seamlessly

### Implementation for User Story 4

- [ ] T032 [US4] Add conversation list endpoint GET /api/conversations in backend/src/api/chat.py to retrieve user's conversations
- [ ] T033 [US4] Add conversation retrieval endpoint GET /api/conversations/{conversation_id} in backend/src/api/chat.py
- [ ] T034 [P] [US4] Create ConversationList component in frontend/src/components/chat/ConversationList.tsx
- [ ] T035 [US4] Integrate ConversationList into chat page in frontend/src/app/(protected)/chat/page.tsx with conversation switching
- [ ] T036 [US4] Add conversation history loading on page mount in frontend/src/app/(protected)/chat/page.tsx

**Checkpoint**: All user stories should now be independently functional with full persistence

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Error handling, logging, and production readiness improvements

- [ ] T037 [P] Add comprehensive error handling for OpenAI API failures in backend/src/agent/orchestrator.py
- [ ] T038 [P] Add error handling for MCP tool execution failures in backend/src/mcp/tools/ (all tool files)
- [ ] T039 [P] Add structured logging for agent invocations in backend/src/agent/orchestrator.py
- [ ] T040 [P] Add structured logging for tool calls in backend/src/mcp/server.py
- [ ] T041 [P] Add loading states and error messages in frontend/src/components/chat/ChatInterface.tsx
- [ ] T042 [P] Add authentication error handling (401 redirect) in frontend/src/lib/api/chat.ts
- [ ] T043 Add context window management (token-based with 50-message fallback) in backend/src/core/conversation_helpers.py
- [ ] T044 Add conversation title auto-generation from first message in backend/src/api/chat.py
- [ ] T045 [P] Add database indexes for performance in backend/alembic/versions/010_add_conversation_indexes.py
- [ ] T046 Run quickstart.md validation scenarios

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3 → P4)
- **Polish (Phase 7)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Builds on US1 but independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Builds on US1 but independently testable
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Validates architecture, independently testable

### Within Each User Story

- Models before services
- MCP tools before agent configuration
- Backend endpoints before frontend components
- Core components before integration
- Story complete before moving to next priority

### Parallel Opportunities

- **Phase 1**: T002, T003, T004 (all model files) can run in parallel
- **Phase 2**: T006, T007, T008, T009, T010, T011 can run in parallel after dependencies installed
- **Phase 3 (US1)**: T012 and T013 together, then T016, T017, T018 can run in parallel
- **Phase 4 (US2)**: T022, T023 can run in parallel, then T026 separately
- **Phase 5 (US3)**: T028, T029 can run in parallel
- **Phase 6 (US4)**: T034 can run in parallel with backend work
- **Phase 7**: T037, T038, T039, T040, T041, T042, T045 can all run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch MCP tool and registration together:
Task: "Create add_task MCP tool in backend/src/mcp/tools/add_task.py"
Task: "Register add_task tool with MCP server in backend/src/mcp/server.py"

# Launch frontend components together:
Task: "Create chat API client in frontend/src/lib/api/chat.ts"
Task: "Create ChatMessage component in frontend/src/components/chat/ChatMessage.tsx"
Task: "Create MessageList component in frontend/src/components/chat/MessageList.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (database schema)
2. Complete Phase 2: Foundational (MCP server, agent infrastructure) - CRITICAL
3. Complete Phase 3: User Story 1 (natural language task creation)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (T012-T021)
   - Developer B: User Story 2 (T022-T027)
   - Developer C: User Story 3 (T028-T031)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- All MCP tools use TokenClaim("sub") for automatic user isolation
- Agent orchestrator reconstructs conversation from database on every request (stateless)
- Frontend uses existing Better Auth JWT token handling pattern
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
