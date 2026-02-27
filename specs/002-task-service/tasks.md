# Tasks: Backend Task Service

**Input**: Design documents from `/specs/002-task-service/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/tasks.openapi.yaml

**Tests**: Tests are NOT included in this task list as they were not explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app structure**: `backend/src/`, `frontend/src/`
- Backend tasks extend existing FastAPI application
- Frontend tasks not included (backend-only feature)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify existing infrastructure is ready for task service implementation

- [X] T001 Verify backend dependencies are installed (FastAPI, SQLModel, psycopg, Alembic)
- [X] T002 Verify database connection is configured and operational
- [X] T003 Verify authentication layer (feature 001) is functional and get_current_user dependency is available

**Checkpoint**: Infrastructure verified - foundational work can begin

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core Task entity and database schema that ALL user stories depend on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 [P] Create Task model with SQLModel in backend/src/models/task.py
- [X] T005 [P] Create base task schemas (TaskBase) in backend/src/api/schemas/tasks.py
- [X] T006 Create Alembic migration 003_create_tasks_table.py in backend/alembic/versions/
- [X] T007 Run Alembic migration to create tasks table with indexes
- [X] T008 Create tasks router file in backend/src/api/tasks.py
- [X] T009 Register tasks router in backend/src/main.py

**Checkpoint**: Foundation ready - Task model exists, database schema created, router registered. User story implementation can now begin in parallel.

---

## Phase 3: User Story 1 - Create New Tasks (Priority: P1) 🎯 MVP

**Goal**: Enable authenticated users to create new tasks with title and optional description

**Independent Test**: Authenticate a user, POST to /api/tasks with title and description, verify task is created with unique ID and associated with user

### Implementation for User Story 1

- [X] T010 [P] [US1] Create TaskCreateRequest schema in backend/src/api/schemas/tasks.py
- [X] T011 [P] [US1] Create TaskResponse schema in backend/src/api/schemas/tasks.py
- [X] T012 [US1] Implement POST /api/tasks endpoint in backend/src/api/tasks.py
- [X] T013 [US1] Add user_id extraction from get_current_user dependency
- [X] T014 [US1] Add title validation (not empty, max 500 chars)
- [X] T015 [US1] Add description validation (max 5000 chars if provided)
- [X] T016 [US1] Add error handling for validation failures (400 Bad Request)
- [X] T017 [US1] Add error handling for database errors (500 Internal Server Error)
- [ ] T018 [US1] Test endpoint manually using quickstart.md Scenario 1

**Checkpoint**: Users can create tasks. This is the MVP - system has immediate value.

---

## Phase 4: User Story 2 - View Task List (Priority: P2)

**Goal**: Enable authenticated users to retrieve their complete task list and view individual tasks

**Independent Test**: Create multiple tasks for a user, GET /api/tasks, verify all tasks returned and belong only to that user

### Implementation for User Story 2

- [X] T019 [US2] Implement GET /api/tasks endpoint (list all user tasks) in backend/src/api/tasks.py
- [X] T020 [US2] Add user_id filtering to list query
- [X] T021 [US2] Add ordering by created_at descending
- [X] T022 [US2] Implement GET /api/tasks/{task_id} endpoint (single task) in backend/src/api/tasks.py
- [X] T023 [US2] Add user_id filtering to single task query
- [X] T024 [US2] Add 404 error handling for task not found
- [X] T025 [US2] Add 403 error handling for unauthorized access (wrong user)
- [ ] T026 [US2] Test endpoints manually using quickstart.md Scenario 1 and Scenario 5

**Checkpoint**: Users can view their tasks. Combined with US1, users have complete read-write cycle.

---

## Phase 5: User Story 3 - Mark Tasks Complete (Priority: P3)

**Goal**: Enable authenticated users to toggle task completion status

**Independent Test**: Create a task, PATCH /api/tasks/{task_id}/complete with completed=true, verify status updates and persists

### Implementation for User Story 3

- [X] T027 [P] [US3] Create TaskCompletionRequest schema in backend/src/api/schemas/tasks.py
- [X] T028 [US3] Implement PATCH /api/tasks/{task_id}/complete endpoint in backend/src/api/tasks.py
- [X] T029 [US3] Add user_id filtering to ensure ownership
- [X] T030 [US3] Add completion status toggle logic
- [X] T031 [US3] Update updated_at timestamp on completion change
- [X] T032 [US3] Add 404 error handling for task not found
- [X] T033 [US3] Add 403 error handling for unauthorized access
- [ ] T034 [US3] Test endpoint manually using quickstart.md Scenario 2

**Checkpoint**: Users can track task completion. Core value proposition delivered.

---

## Phase 6: User Story 4 - Update Task Details (Priority: P4)

**Goal**: Enable authenticated users to modify task title and description

**Independent Test**: Create a task, PUT /api/tasks/{task_id} with new title and description, verify changes persist

### Implementation for User Story 4

- [X] T035 [P] [US4] Create TaskUpdateRequest schema in backend/src/api/schemas/tasks.py
- [X] T036 [US4] Implement PUT /api/tasks/{task_id} endpoint in backend/src/api/tasks.py
- [X] T037 [US4] Add user_id filtering to ensure ownership
- [X] T038 [US4] Add title validation (not empty, max 500 chars)
- [X] T039 [US4] Add description validation (max 5000 chars if provided)
- [X] T040 [US4] Update updated_at timestamp on modification
- [X] T041 [US4] Add 404 error handling for task not found
- [X] T042 [US4] Add 403 error handling for unauthorized access
- [X] T043 [US4] Add 400 error handling for validation failures
- [ ] T044 [US4] Test endpoint manually using quickstart.md Scenario 3

**Checkpoint**: Users can modify tasks. Flexibility enhancement complete.

---

## Phase 7: User Story 5 - Delete Tasks (Priority: P5)

**Goal**: Enable authenticated users to permanently remove tasks

**Independent Test**: Create a task, DELETE /api/tasks/{task_id}, verify task is removed and no longer appears in list

### Implementation for User Story 5

- [X] T045 [US5] Implement DELETE /api/tasks/{task_id} endpoint in backend/src/api/tasks.py
- [X] T046 [US5] Add user_id filtering to ensure ownership
- [X] T047 [US5] Add permanent deletion logic
- [X] T048 [US5] Add 404 error handling for task not found
- [X] T049 [US5] Add 403 error handling for unauthorized access
- [X] T050 [US5] Return success message on deletion
- [ ] T051 [US5] Test endpoint manually using quickstart.md Scenario 4
- [ ] T048 [US5] Add 404 error handling for task not found
- [ ] T049 [US5] Add 403 error handling for unauthorized access
- [ ] T050 [US5] Return success message on deletion
- [ ] T051 [US5] Test endpoint manually using quickstart.md Scenario 4

**Checkpoint**: Users can delete tasks. All CRUD operations complete.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final validation

- [X] T052 [P] Add comprehensive error messages for all validation failures
- [X] T053 [P] Add logging for all task operations (create, read, update, delete)
- [X] T054 [P] Update backend/README.md with task endpoints documentation
- [X] T055 Verify all endpoints return correct HTTP status codes per contracts/tasks.openapi.yaml
- [ ] T056 Run complete validation using quickstart.md Scenarios 1-8
- [ ] T057 Verify data isolation using quickstart.md Scenario 5 (cross-user access blocked)
- [ ] T058 Verify validation error handling using quickstart.md Scenario 6
- [ ] T059 Verify authentication error handling using quickstart.md Scenario 7
- [ ] T060 Run complete user journey using quickstart.md Scenario 8

**Checkpoint**: All user stories validated, documentation complete, ready for deployment

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3 → P4 → P5)
- **Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Independent of US1 but builds on create capability
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Independent of US1/US2
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Independent of US1/US2/US3
- **User Story 5 (P5)**: Can start after Foundational (Phase 2) - Independent of US1/US2/US3/US4

**Note**: All user stories are independently testable. Each can be implemented and validated without waiting for other stories.

### Within Each User Story

- Schemas before endpoints (schemas define request/response structure)
- Core endpoint implementation before error handling
- Error handling before testing
- Story complete before moving to next priority

### Parallel Opportunities

- **Setup (Phase 1)**: All 3 tasks can run in parallel
- **Foundational (Phase 2)**: T004 and T005 can run in parallel (different files)
- **User Story 1**: T010 and T011 can run in parallel (different schemas in same file)
- **User Story 3**: T027 can run in parallel with other schema tasks
- **User Story 4**: T035 can run in parallel with other schema tasks
- **Polish (Phase 8)**: T052, T053, T054 can run in parallel (different files)
- **Between User Stories**: Once Foundational is complete, ALL user stories (US1-US5) can be worked on in parallel by different developers

---

## Parallel Example: Foundational Phase

```bash
# Launch schema tasks together:
Task: "Create Task model with SQLModel in backend/src/models/task.py"
Task: "Create base task schemas (TaskBase) in backend/src/api/schemas/tasks.py"

# Then run sequential tasks:
Task: "Create Alembic migration 003_create_tasks_table.py"
Task: "Run Alembic migration to create tasks table"
```

## Parallel Example: User Story 1

```bash
# Launch schema tasks together:
Task: "Create TaskCreateRequest schema in backend/src/api/schemas/tasks.py"
Task: "Create TaskResponse schema in backend/src/api/schemas/tasks.py"

# Then implement endpoint:
Task: "Implement POST /api/tasks endpoint in backend/src/api/tasks.py"
```

## Parallel Example: Multiple User Stories

```bash
# After Foundational phase completes, launch all user stories in parallel:
Developer A: "Implement User Story 1 (Create Tasks)"
Developer B: "Implement User Story 2 (View Tasks)"
Developer C: "Implement User Story 3 (Mark Complete)"
Developer D: "Implement User Story 4 (Update Tasks)"
Developer E: "Implement User Story 5 (Delete Tasks)"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (verify infrastructure)
2. Complete Phase 2: Foundational (CRITICAL - Task model and database)
3. Complete Phase 3: User Story 1 (Create Tasks)
4. **STOP and VALIDATE**: Test US1 independently using quickstart.md Scenario 1
5. Deploy/demo if ready - users can now create and persist tasks

**MVP Delivered**: Users can create tasks with title and description. Immediate value.

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready (9 tasks)
2. Add User Story 1 → Test independently → Deploy/Demo (9 tasks) **MVP!**
3. Add User Story 2 → Test independently → Deploy/Demo (8 tasks)
4. Add User Story 3 → Test independently → Deploy/Demo (8 tasks)
5. Add User Story 4 → Test independently → Deploy/Demo (10 tasks)
6. Add User Story 5 → Test independently → Deploy/Demo (7 tasks)
7. Add Polish → Final validation → Deploy (9 tasks)

Each story adds value without breaking previous stories.

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (9 tasks)
2. Once Foundational is done:
   - Developer A: User Story 1 (9 tasks)
   - Developer B: User Story 2 (8 tasks)
   - Developer C: User Story 3 (8 tasks)
   - Developer D: User Story 4 (10 tasks)
   - Developer E: User Story 5 (7 tasks)
3. Stories complete and integrate independently
4. Team completes Polish together (9 tasks)

**Total**: 60 tasks across 8 phases

---

## Task Count Summary

- **Phase 1 (Setup)**: 3 tasks
- **Phase 2 (Foundational)**: 6 tasks
- **Phase 3 (US1 - Create)**: 9 tasks
- **Phase 4 (US2 - View)**: 8 tasks
- **Phase 5 (US3 - Complete)**: 8 tasks
- **Phase 6 (US4 - Update)**: 10 tasks
- **Phase 7 (US5 - Delete)**: 7 tasks
- **Phase 8 (Polish)**: 9 tasks

**Total**: 60 tasks

**Parallel Opportunities**: 8 tasks can run in parallel (marked with [P])

**MVP Scope**: Phases 1-3 (18 tasks) deliver independently testable task creation capability

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- All tasks include exact file paths for immediate execution
- Tests not included as they were not requested in specification
- Validation performed manually using quickstart.md scenarios
