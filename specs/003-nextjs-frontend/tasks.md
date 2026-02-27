# Tasks: Frontend Web Application (Next.js 16+)

**Input**: Design documents from `/specs/003-nextjs-frontend/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are NOT explicitly requested in the specification, so test tasks are excluded from this implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `frontend/src/` for source code
- All paths are relative to repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create frontend directory structure per plan.md (app/, components/, lib/, types/, styles/)
- [x] T002 Initialize Next.js 16+ project with TypeScript in frontend/ directory
- [x] T003 [P] Install core dependencies: React 18+, Better Auth, Tailwind CSS, React Hook Form, Zod
- [x] T004 [P] Configure TypeScript in frontend/tsconfig.json with strict mode
- [x] T005 [P] Configure Tailwind CSS in frontend/tailwind.config.js with mobile-first breakpoints
- [x] T006 [P] Configure Next.js in frontend/next.config.js for App Router
- [x] T007 [P] Create environment variable template in frontend/.env.local.example
- [x] T008 [P] Setup global styles in frontend/src/styles/globals.css with Tailwind directives

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T009 [P] Create TypeScript type definitions in frontend/src/types/user.ts (User interface)
- [x] T010 [P] Create TypeScript type definitions in frontend/src/types/task.ts (Task interface)
- [x] T011 [P] Create TypeScript type definitions in frontend/src/types/api.ts (API request/response types)
- [x] T012 [P] Create error handling utilities in frontend/src/lib/utils/errors.ts (ApiError, UnauthorizedError classes)
- [x] T013 Create base API client in frontend/src/lib/api/client.ts with JWT injection and error handling
- [x] T014 [P] Create task-specific API methods in frontend/src/lib/api/tasks.ts (getTasks, createTask, updateTask, deleteTask, toggleCompletion)
- [x] T015 [P] Create validation schemas in frontend/src/lib/utils/validation.ts using Zod (taskSchema, signUpSchema, signInSchema)
- [x] T016 [P] Create generic UI Button component in frontend/src/components/ui/Button.tsx
- [x] T017 [P] Create generic UI Input component in frontend/src/components/ui/Input.tsx
- [x] T018 [P] Create generic UI LoadingSpinner component in frontend/src/components/ui/LoadingSpinner.tsx
- [x] T019 [P] Create generic UI ErrorMessage component in frontend/src/components/ui/ErrorMessage.tsx

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - User Authentication (Priority: P1) 🎯 MVP

**Goal**: Enable users to sign up, sign in, and maintain authenticated sessions with JWT tokens

**Independent Test**: Sign up with valid credentials, sign out, sign back in, verify session persists across browser restarts, confirm unauthenticated users are redirected to sign-in

### Implementation for User Story 1

- [x] T020 [P] [US1] Configure Better Auth in frontend/src/lib/auth/better-auth.ts with email/password provider
- [x] T021 [P] [US1] Create session management utilities in frontend/src/lib/auth/session.ts (getSession, clearSession)
- [x] T022 [US1] Create AuthProvider context in frontend/src/lib/auth/AuthProvider.tsx with sign-in, sign-up, sign-out methods
- [x] T023 [US1] Create useAuth custom hook in frontend/src/lib/auth/useAuth.ts
- [x] T024 [P] [US1] Create SignUpForm component in frontend/src/components/auth/SignUpForm.tsx with validation
- [x] T025 [P] [US1] Create SignInForm component in frontend/src/components/auth/SignInForm.tsx with validation
- [x] T026 [US1] Create root layout in frontend/src/app/layout.tsx with AuthProvider wrapper
- [x] T027 [P] [US1] Create landing page in frontend/src/app/page.tsx with redirect logic
- [x] T028 [P] [US1] Create sign-up page in frontend/src/app/(auth)/sign-up/page.tsx
- [x] T029 [P] [US1] Create sign-in page in frontend/src/app/(auth)/sign-in/page.tsx
- [x] T030 [US1] Create middleware in frontend/src/middleware.ts to protect routes and redirect unauthenticated users
- [x] T031 [US1] Implement session expiration detection in API client (401 handling triggers re-authentication)
- [x] T032 [US1] Add sign-out functionality to root layout with clear session and redirect

**Checkpoint**: At this point, User Story 1 should be fully functional - users can sign up, sign in, sign out, and sessions persist correctly

---

## Phase 4: User Story 2 - View Tasks Dashboard (Priority: P2)

**Goal**: Display all user tasks in a responsive dashboard with loading states and empty states

**Independent Test**: Sign in, verify tasks are displayed ordered by creation date (newest first), test empty state with no tasks, verify loading indicator appears during fetch, test responsive layout on mobile and desktop

### Implementation for User Story 2

- [x] T033 [P] [US2] Create TaskList component in frontend/src/components/tasks/TaskList.tsx with responsive grid layout
- [x] T034 [P] [US2] Create TaskItem component in frontend/src/components/tasks/TaskItem.tsx with task display
- [x] T035 [P] [US2] Create EmptyState component in frontend/src/components/tasks/EmptyState.tsx
- [x] T036 [US2] Create dashboard page in frontend/src/app/(protected)/dashboard/page.tsx with task fetching logic
- [x] T037 [US2] Implement loading state in dashboard page using LoadingSpinner component
- [x] T038 [US2] Implement empty state in dashboard page when no tasks exist
- [x] T039 [US2] Implement error handling in dashboard page with retry mechanism
- [x] T040 [US2] Add responsive styling to TaskList for mobile (320px), tablet (768px), desktop (1024px+)
- [x] T041 [US2] Ensure tasks are ordered by createdAt descending in dashboard page

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - users can authenticate and view their tasks

---

## Phase 5: User Story 3 - Create New Tasks (Priority: P3)

**Goal**: Enable users to create new tasks with title and optional description

**Independent Test**: Click "Create Task" button, enter title and description, submit, verify task appears at top of dashboard, test validation errors for missing title and title exceeding 500 characters

### Implementation for User Story 3

- [x] T042 [P] [US3] Create TaskForm component in frontend/src/components/tasks/TaskForm.tsx with React Hook Form and Zod validation
- [x] T043 [US3] Add "Create Task" button to dashboard page
- [x] T044 [US3] Implement modal or inline form display for task creation in dashboard page
- [x] T045 [US3] Implement form submission logic in TaskForm calling API client createTask method
- [x] T046 [US3] Add optimistic UI update to dashboard page (add task to list immediately)
- [x] T047 [US3] Implement error handling in TaskForm with error message display and input preservation
- [x] T048 [US3] Add form validation feedback for title (required, 1-500 chars) and description (max 5000 chars)
- [x] T049 [US3] Refresh task list after successful creation to ensure consistency

**Checkpoint**: All user stories 1-3 should now be independently functional - users can authenticate, view tasks, and create new tasks

---

## Phase 6: User Story 4 - Edit Existing Tasks (Priority: P4)

**Goal**: Enable users to edit task title, description, and completion status

**Independent Test**: Click "Edit" on a task, modify title/description, submit, verify changes are saved and reflected immediately, test validation errors, test cancel functionality

### Implementation for User Story 4

- [x] T050 [P] [US4] Create TaskEditForm component in frontend/src/components/tasks/TaskEditForm.tsx with pre-filled data
- [x] T051 [US4] Add "Edit" button to TaskItem component
- [x] T052 [US4] Implement modal or inline form display for task editing in TaskItem
- [x] T053 [US4] Implement form submission logic in TaskEditForm calling API client updateTask method
- [x] T054 [US4] Add optimistic UI update to dashboard page (update task in list immediately)
- [x] T055 [US4] Implement error handling in TaskEditForm with error message display and input preservation
- [x] T056 [US4] Add cancel functionality to TaskEditForm that closes form without saving
- [x] T057 [US4] Refresh task list after successful update to ensure consistency

**Checkpoint**: All user stories 1-4 should now be independently functional - users can authenticate, view, create, and edit tasks

---

## Phase 7: User Story 5 - Delete Tasks (Priority: P5)

**Goal**: Enable users to delete tasks with confirmation dialog

**Independent Test**: Click "Delete" on a task, confirm deletion in dialog, verify task is removed from dashboard, test cancel functionality, test error handling

### Implementation for User Story 5

- [x] T058 [P] [US5] Create DeleteConfirmDialog component in frontend/src/components/tasks/DeleteConfirmDialog.tsx
- [x] T059 [US5] Add "Delete" button to TaskItem component
- [x] T060 [US5] Implement dialog display logic in TaskItem when delete button is clicked
- [x] T061 [US5] Implement delete confirmation logic in DeleteConfirmDialog calling API client deleteTask method
- [x] T062 [US5] Add optimistic UI update to dashboard page (remove task from list immediately)
- [x] T063 [US5] Implement error handling in DeleteConfirmDialog with error message display and task restoration on failure
- [x] T064 [US5] Add cancel functionality to DeleteConfirmDialog that closes dialog without deleting
- [x] T065 [US5] Refresh task list after successful deletion to ensure consistency

**Checkpoint**: All user stories 1-5 should now be independently functional - users can authenticate, view, create, edit, and delete tasks

---

## Phase 8: User Story 6 - Toggle Task Completion (Priority: P6)

**Goal**: Enable users to mark tasks as complete or incomplete with visual feedback

**Independent Test**: Click completion toggle on a task, verify completion status changes immediately with visual indication (strikethrough, checkmark), test error handling with UI reversion, test rapid toggling

### Implementation for User Story 6

- [x] T066 [US6] Add completion toggle (checkbox) to TaskItem component
- [x] T067 [US6] Implement toggle click handler in TaskItem calling API client toggleTaskCompletion method
- [x] T068 [US6] Add optimistic UI update to TaskItem (update completed status immediately)
- [x] T069 [US6] Add visual indication for completed tasks in TaskItem (strikethrough text, checkmark icon)
- [x] T070 [US6] Implement error handling in TaskItem with UI reversion on API failure
- [x] T071 [US6] Add debouncing or request queuing to handle rapid toggling without race conditions
- [x] T072 [US6] Refresh task list after successful toggle to ensure consistency

**Checkpoint**: All user stories 1-6 should now be independently functional - complete CRUD operations with authentication

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final validation

- [x] T073 [P] Add loading states to all form submissions (disable buttons, show spinners)
- [x] T074 [P] Implement consistent error message styling across all components
- [x] T075 [P] Add keyboard navigation support for all interactive elements
- [x] T076 [P] Add ARIA labels to icon-only buttons for accessibility
- [x] T077 [P] Ensure minimum 44x44px touch targets on mobile for all interactive elements
- [x] T078 [P] Add focus indicators for keyboard users across all components
- [x] T079 [P] Implement proper semantic HTML (button, nav, main, article) throughout app
- [x] T080 [P] Verify color contrast meets WCAG AA minimum across all components
- [x] T081 [P] Add meta tags for SEO in root layout
- [x] T082 [P] Add favicon and app icons in frontend/public/
- [ ] T083 Test responsive design on real devices (mobile, tablet, desktop)
- [ ] T084 Run Lighthouse audit and ensure scores 90+ for Performance, Accessibility, Best Practices
- [ ] T085 Validate all user stories against acceptance scenarios from spec.md
- [ ] T086 Run quickstart.md validation scenarios
- [x] T087 [P] Update README.md with setup instructions and architecture overview
- [x] T088 Verify environment variables are properly configured and documented

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-8)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3 → P4 → P5 → P6)
- **Polish (Phase 9)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Requires US1 for authentication but is independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Requires US1 for authentication and US2 for dashboard display
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - Requires US1 for authentication and US2 for task display
- **User Story 5 (P5)**: Can start after Foundational (Phase 2) - Requires US1 for authentication and US2 for task display
- **User Story 6 (P6)**: Can start after Foundational (Phase 2) - Requires US1 for authentication and US2 for task display

### Within Each User Story

- Foundation tasks (types, API client, validation) before components
- Generic UI components before feature-specific components
- Context providers before pages that use them
- Forms before pages that display them
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- **Phase 1 (Setup)**: All tasks marked [P] can run in parallel (T003-T008)
- **Phase 2 (Foundational)**: All tasks marked [P] can run in parallel (T009-T019)
- **Within User Stories**: Tasks marked [P] can run in parallel within each story
  - US1: T020-T021, T024-T025, T027-T029 can run in parallel
  - US2: T033-T035 can run in parallel
  - US3: T042 can start early
  - US4: T050 can start early
  - US5: T058 can start early
- **Phase 9 (Polish)**: All tasks marked [P] can run in parallel (T073-T082, T087)

---

## Parallel Example: User Story 1 (Authentication)

```bash
# Launch foundational auth components together:
Task: "Configure Better Auth in frontend/src/lib/auth/better-auth.ts"
Task: "Create session management utilities in frontend/src/lib/auth/session.ts"

# Launch form components together:
Task: "Create SignUpForm component in frontend/src/components/auth/SignUpForm.tsx"
Task: "Create SignInForm component in frontend/src/components/auth/SignInForm.tsx"

# Launch page components together:
Task: "Create landing page in frontend/src/app/page.tsx"
Task: "Create sign-up page in frontend/src/app/(auth)/sign-up/page.tsx"
Task: "Create sign-in page in frontend/src/app/(auth)/sign-in/page.tsx"
```

---

## Parallel Example: User Story 2 (Dashboard)

```bash
# Launch all task display components together:
Task: "Create TaskList component in frontend/src/components/tasks/TaskList.tsx"
Task: "Create TaskItem component in frontend/src/components/tasks/TaskItem.tsx"
Task: "Create EmptyState component in frontend/src/components/tasks/EmptyState.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T008)
2. Complete Phase 2: Foundational (T009-T019) - CRITICAL - blocks all stories
3. Complete Phase 3: User Story 1 (T020-T032)
4. **STOP and VALIDATE**: Test User Story 1 independently
   - Sign up with valid credentials
   - Sign out
   - Sign back in
   - Verify session persists across browser restarts
   - Confirm unauthenticated users are redirected
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready (T001-T019)
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!) (T020-T032)
3. Add User Story 2 → Test independently → Deploy/Demo (T033-T041)
4. Add User Story 3 → Test independently → Deploy/Demo (T042-T049)
5. Add User Story 4 → Test independently → Deploy/Demo (T050-T057)
6. Add User Story 5 → Test independently → Deploy/Demo (T058-T065)
7. Add User Story 6 → Test independently → Deploy/Demo (T066-T072)
8. Add Polish → Final validation → Production deploy (T073-T088)
9. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together (T001-T019)
2. Once Foundational is done:
   - Developer A: User Story 1 (T020-T032)
   - Developer B: User Story 2 (T033-T041) - starts after US1 auth is available
   - Developer C: User Story 3 (T042-T049) - starts after US1 auth and US2 dashboard are available
3. Stories complete and integrate independently
4. Continue with US4, US5, US6 in parallel or sequentially

---

## Task Summary

**Total Tasks**: 88 tasks

**Tasks by Phase**:
- Phase 1 (Setup): 8 tasks
- Phase 2 (Foundational): 11 tasks
- Phase 3 (US1 - Authentication): 13 tasks
- Phase 4 (US2 - Dashboard): 9 tasks
- Phase 5 (US3 - Create Tasks): 8 tasks
- Phase 6 (US4 - Edit Tasks): 8 tasks
- Phase 7 (US5 - Delete Tasks): 8 tasks
- Phase 8 (US6 - Toggle Completion): 7 tasks
- Phase 9 (Polish): 16 tasks

**Parallel Opportunities**: 35 tasks marked [P] can run in parallel within their phases

**Independent Test Criteria**:
- US1: Sign up, sign in, sign out, session persistence, redirect unauthenticated users
- US2: View tasks, loading states, empty states, responsive layout, error handling
- US3: Create task form, validation, optimistic UI, error handling
- US4: Edit task form, pre-filled data, validation, cancel functionality
- US5: Delete confirmation, optimistic UI, error handling, cancel functionality
- US6: Toggle completion, visual feedback, optimistic UI, error handling

**Suggested MVP Scope**: Phase 1 + Phase 2 + Phase 3 (User Story 1 only) = 32 tasks

---

## Notes

- [P] tasks = different files, no dependencies within phase
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Tests are NOT included as they were not explicitly requested in the specification
- All tasks follow strict checklist format: `- [ ] [TaskID] [P?] [Story?] Description with file path`
- File paths are exact and match the project structure from plan.md
- Tasks are organized to enable incremental delivery and parallel execution
