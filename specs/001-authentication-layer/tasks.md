---
description: "Task list for Authentication & Identity Layer implementation"
---

# Tasks: Authentication & Identity Layer

**Input**: Design documents from `/specs/001-authentication-layer/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are OPTIONAL - not included in this task list as they were not explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`
- Paths shown below follow the web application structure from plan.md

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create backend directory structure (src/models/, src/auth/, src/api/, src/core/)
- [x] T002 Create frontend directory structure (src/lib/, src/app/, src/components/)
- [x] T003 [P] Initialize FastAPI project with dependencies (FastAPI, SQLModel, PyJWT, passlib, python-dotenv) in backend/requirements.txt
- [x] T004 [P] Initialize Next.js project with dependencies (Better Auth, TypeScript) in frontend/package.json
- [x] T005 [P] Create backend environment configuration template in backend/.env.example
- [x] T006 [P] Create frontend environment configuration template in frontend/.env.local.example
- [x] T007 [P] Configure SQLModel database connection in backend/src/core/database.py
- [x] T008 [P] Create FastAPI main application file in backend/src/main.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T009 Create User model with SQLModel in backend/src/models/user.py
- [x] T010 [P] Create password hashing utilities in backend/src/core/security.py
- [x] T011 [P] Create environment configuration loader in backend/src/core/config.py
- [x] T012 Create database migration for User table in backend/alembic/versions/001_create_users_table.py
- [x] T013 Create Task model with SQLModel in backend/src/models/task.py
- [x] T014 Create database migration for Task table in backend/alembic/versions/002_create_tasks_table.py
- [x] T015 [P] Implement JWT token generation utility in backend/src/auth/jwt.py
- [x] T016 [P] Implement JWT token verification utility in backend/src/auth/jwt.py
- [x] T017 Create authentication dependency for FastAPI in backend/src/auth/dependencies.py
- [x] T018 [P] Configure Better Auth with JWT plugin in frontend/src/lib/auth.ts
- [x] T019 [P] Create centralized API client with automatic JWT attachment in frontend/src/lib/api-client.ts

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - New User Registration (Priority: P1) 🎯 MVP

**Goal**: Enable new users to create accounts with email and password

**Independent Test**: Submit registration form with valid credentials and verify account creation

### Implementation for User Story 1

- [x] T020 [P] [US1] Create registration request/response schemas in backend/src/api/schemas/auth.py
- [x] T021 [US1] Implement registration endpoint POST /auth/register in backend/src/api/auth.py
- [x] T022 [US1] Add email validation logic to registration endpoint in backend/src/api/auth.py
- [x] T023 [US1] Add password validation logic (min 8 chars, uppercase, lowercase, number) in backend/src/api/auth.py
- [x] T024 [US1] Add duplicate email check to registration endpoint in backend/src/api/auth.py
- [x] T025 [P] [US1] Create registration page UI in frontend/src/app/(auth)/sign-up/page.tsx
- [x] T026 [P] [US1] Create registration form component in frontend/src/components/auth/RegisterForm.tsx
- [x] T027 [US1] Add client-side email validation to registration form in frontend/src/components/auth/RegisterForm.tsx
- [x] T028 [US1] Add client-side password validation to registration form in frontend/src/components/auth/RegisterForm.tsx
- [x] T029 [US1] Integrate registration form with Better Auth in frontend/src/components/auth/RegisterForm.tsx
- [x] T030 [US1] Add error handling for duplicate email in frontend/src/components/auth/RegisterForm.tsx
- [x] T031 [US1] Add success redirect to sign-in page after registration in frontend/src/app/(auth)/sign-up/page.tsx

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - User Sign In (Priority: P2)

**Goal**: Enable existing users to authenticate and receive JWT tokens

**Independent Test**: Submit sign-in form with valid credentials and verify authentication

### Implementation for User Story 2

- [x] T032 [P] [US2] Create sign-in request/response schemas in backend/src/api/schemas/auth.py
- [x] T033 [US2] Implement sign-in endpoint POST /auth/sign-in in backend/src/api/auth.py
- [x] T034 [US2] Add email lookup logic to sign-in endpoint in backend/src/api/auth.py
- [x] T035 [US2] Add password verification logic to sign-in endpoint in backend/src/api/auth.py
- [x] T036 [US2] Add JWT token generation to sign-in endpoint in backend/src/api/auth.py
- [x] T037 [US2] Add token expiry configuration (24 hours) in backend/src/api/auth.py
- [x] T038 [P] [US2] Create sign-in page UI in frontend/src/app/(auth)/sign-in/page.tsx
- [x] T039 [P] [US2] Create sign-in form component in frontend/src/components/auth/SignInForm.tsx
- [x] T040 [US2] Integrate sign-in form with Better Auth in frontend/src/components/auth/SignInForm.tsx
- [x] T041 [US2] Add error handling for invalid credentials in frontend/src/components/auth/SignInForm.tsx
- [x] T042 [US2] Add success redirect to task dashboard after sign-in in frontend/src/app/(auth)/sign-in/page.tsx
- [x] T043 [US2] Configure httpOnly cookie storage for JWT in frontend/src/lib/auth.ts
- [x] T044 [US2] Verify token persistence across browser sessions in frontend/src/lib/auth.ts

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Protected Task Access (Priority: P3)

**Goal**: Enable authenticated users to manage their own tasks with strict data isolation

**Independent Test**: Create tasks as User A, sign in as User B, verify User B cannot see User A's tasks

### Implementation for User Story 3

- [x] T045 [P] [US3] Create task request/response schemas in backend/src/api/schemas/tasks.py
- [x] T046 [US3] Implement GET /tasks endpoint with user_id filtering in backend/src/api/tasks.py
- [x] T047 [US3] Implement POST /tasks endpoint with user_id association in backend/src/api/tasks.py
- [x] T048 [US3] Implement GET /tasks/{task_id} endpoint with ownership verification in backend/src/api/tasks.py
- [x] T049 [US3] Implement PUT /tasks/{task_id} endpoint with ownership verification in backend/src/api/tasks.py
- [x] T050 [US3] Implement DELETE /tasks/{task_id} endpoint with ownership verification in backend/src/api/tasks.py
- [x] T051 [US3] Add authentication dependency to all task endpoints in backend/src/api/tasks.py
- [x] T052 [US3] Add user_id extraction from JWT to task endpoints in backend/src/api/tasks.py
- [x] T053 [US3] Add 404 error for tasks not belonging to user in backend/src/api/tasks.py
- [x] T054 [P] [US3] Create task list page UI in frontend/src/app/(protected)/tasks/page.tsx
- [x] T055 [P] [US3] Create task list component in frontend/src/components/tasks/TaskList.tsx
- [x] T056 [P] [US3] Create task item component in frontend/src/components/tasks/TaskItem.tsx
- [x] T057 [P] [US3] Create new task form component in frontend/src/components/tasks/NewTaskForm.tsx
- [x] T058 [US3] Integrate task list with API client in frontend/src/components/tasks/TaskList.tsx
- [x] T059 [US3] Integrate new task form with API client in frontend/src/components/tasks/NewTaskForm.tsx
- [x] T060 [US3] Add task update functionality in frontend/src/components/tasks/TaskItem.tsx
- [x] T061 [US3] Add task delete functionality in frontend/src/components/tasks/TaskItem.tsx
- [x] T062 [US3] Add task completion toggle in frontend/src/components/tasks/TaskItem.tsx
- [x] T063 [US3] Add route protection middleware for /tasks in frontend/src/middleware.ts

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: User Story 4 - Session Expiry Handling (Priority: P4)

**Goal**: Enforce token expiry and prompt re-authentication

**Independent Test**: Wait for token expiration (or set short expiry), attempt protected action, verify 401 and redirect

### Implementation for User Story 4

- [x] T064 [US4] Add token expiry validation to JWT verification in backend/src/auth/jwt.py
- [x] T065 [US4] Add consistent 401 response for expired tokens in backend/src/auth/dependencies.py
- [x] T066 [US4] Add 401 error handling to API client in frontend/src/lib/api-client.ts
- [x] T067 [US4] Add redirect to sign-in on 401 response in frontend/src/lib/api-client.ts
- [x] T068 [US4] Add token expiry warning notification (optional) in frontend/src/components/auth/TokenExpiryWarning.tsx
- [x] T069 [US4] Test token expiry across all protected endpoints in backend/src/api/tasks.py

**Checkpoint**: Token expiry is enforced consistently across the application

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T070 [P] Add CORS configuration for frontend origin in backend/src/main.py
- [x] T071 [P] Add request/response logging middleware in backend/src/core/middleware.py
- [x] T072 [P] Add global error handler for consistent error responses in backend/src/main.py
- [x] T073 [P] Add loading states to all forms in frontend/src/components/
- [x] T074 [P] Add error toast notifications in frontend/src/components/ui/Toast.tsx
- [x] T075 [P] Add success toast notifications in frontend/src/components/ui/Toast.tsx
- [x] T076 [P] Create README with setup instructions in backend/README.md
- [x] T077 [P] Create README with setup instructions in frontend/README.md
- [x] T078 [P] Document environment variables in backend/.env.example
- [x] T079 [P] Document environment variables in frontend/.env.local.example
- [x] T080 Validate quickstart.md authentication flow end-to-end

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
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - No dependencies on other stories (but logically follows US1)
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Requires US1 and US2 for testing (users need to register and sign in to access tasks)
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Enhances existing authentication flow

### Within Each User Story

- Backend schemas before endpoints
- Models before services
- Services before endpoints
- Frontend components can be built in parallel with backend
- Integration happens after both frontend and backend are complete

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Within each user story, tasks marked [P] can run in parallel
- Backend and frontend work can proceed in parallel for each story

---

## Parallel Example: User Story 1

```bash
# Launch backend and frontend tasks together for User Story 1:
Task: "Create registration request/response schemas in backend/src/api/schemas/auth.py"
Task: "Create registration page UI in frontend/src/app/(auth)/sign-up/page.tsx"
Task: "Create registration form component in frontend/src/components/auth/RegisterForm.tsx"

# After schemas are done, implement endpoint:
Task: "Implement registration endpoint POST /auth/register in backend/src/api/auth.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Registration)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (Registration) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (Sign In) → Test independently → Deploy/Demo
4. Add User Story 3 (Protected Access) → Test independently → Deploy/Demo
5. Add User Story 4 (Session Expiry) → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Registration)
   - Developer B: User Story 2 (Sign In)
   - Developer C: User Story 3 (Protected Access) - waits for US1/US2 for testing
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Backend and frontend can be developed in parallel
- Always filter database queries by authenticated user_id for security
