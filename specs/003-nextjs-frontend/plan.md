# Implementation Plan: Frontend Web Application (Next.js 16+)

**Branch**: `003-nextjs-frontend` | **Date**: 2026-02-17 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-nextjs-frontend/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a production-ready Next.js 16+ frontend application that provides secure authentication via Better Auth, seamless integration with the FastAPI backend task service (feature 002), and an intuitive responsive task management interface. The application will use App Router architecture with clear separation between UI components, authentication logic, and API client utilities. All user interactions (authentication, task CRUD operations, session management) will be handled through a component-driven architecture with optimistic UI updates and comprehensive error handling.

## Technical Context

**Language/Version**: TypeScript 5.x with Next.js 16+ (App Router)
**Primary Dependencies**: Next.js 16+, React 18+, Better Auth, TypeScript, Tailwind CSS (or CSS Modules)
**Storage**: Client-side session storage (JWT tokens via Better Auth), no direct database access
**Testing**: Jest + React Testing Library for unit/component tests, Playwright for E2E tests
**Target Platform**: Modern web browsers (Chrome 90+, Firefox 88+, Safari 14+, Edge 90+), responsive design for mobile/tablet/desktop
**Project Type**: Web application (frontend only, integrates with existing backend)
**Performance Goals**: Initial page load <3s on 3G, interactive response <100ms, task operations <3s, 95% success rate for API calls
**Constraints**: Must use App Router (not Pages Router), JWT in Authorization headers, no direct DB access, environment variables for config, mobile-first responsive design (320px-2560px)
**Scale/Scope**: Single-user sessions, <1000 tasks per user initially (no pagination), 6 user stories (P1-P6), ~15-20 components, integration with 6 backend API endpoints

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| **I. Spec-First Development** | ✅ PASS | Feature specification completed at `specs/003-nextjs-frontend/spec.md` with 6 user stories, 48 functional requirements, and 12 success criteria. Following workflow: spec → plan → tasks → implement. |
| **II. Security by Design** | ✅ PASS | JWT tokens required for all API requests (FR-004). Protected routes enforce authentication (FR-005). Session expiration handled (FR-006). Environment variables for secrets (FR-046, FR-047). No hardcoded credentials. |
| **III. Type-Safe Schemas** | ✅ PASS | TypeScript 5.x for type safety. API response contracts will be typed. Better Auth provides type-safe session management. Input validation via form schemas. |
| **IV. Clean Architecture** | ✅ PASS | Frontend (Next.js) remains independent from backend (FastAPI). Communication only via REST API contracts. No business logic in frontend - only presentation and API orchestration. Backend remains stateless. |
| **V. Automation-First Workflow** | ✅ PASS | Using `/sp.plan` command to generate this plan. Will use `/sp.tasks` for task generation and `/sp.implement` for execution. PHR will be created for this planning session. |
| **VI. Traceability** | ✅ PASS | All functional requirements (FR-001 to FR-048) map to user stories in spec.md. API endpoints documented in backend README.md. RESTful conventions followed. |

**Technology Stack Compliance**:
- ✅ Frontend: Next.js 16+ with App Router (required)
- ✅ Authentication: Better Auth with JWT (required)
- ✅ Backend Integration: FastAPI REST API (existing feature 002)
- ✅ Database: No direct access (backend handles via PostgreSQL)
- ✅ Shared Secret: BETTER_AUTH_SECRET environment variable (documented in constraints)

**Quality Standards Compliance**:
- ✅ API Design: RESTful endpoints with proper HTTP methods and status codes (FR-039 to FR-044)
- ✅ Data Integrity: User data isolation enforced by backend (feature 002), frontend respects JWT user_id
- ✅ User Experience: Responsive design (FR-034 to FR-038), loading states (FR-010), error messages (FR-039), session persistence (FR-003)

**Gate Result**: ✅ ALL CHECKS PASS - Proceed to Phase 0 Research

## Project Structure

### Documentation (this feature)

```text
specs/003-nextjs-frontend/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
│   ├── api-client.ts    # TypeScript API client interface
│   └── types.ts         # API request/response types
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
frontend/
├── src/
│   ├── app/                    # Next.js App Router pages
│   │   ├── layout.tsx          # Root layout with auth provider
│   │   ├── page.tsx            # Landing/redirect page
│   │   ├── (auth)/             # Authentication route group
│   │   │   ├── sign-in/        # Sign-in page
│   │   │   └── sign-up/        # Sign-up page
│   │   └── (protected)/        # Protected route group
│   │       └── dashboard/      # Main dashboard page
│   │           └── page.tsx
│   ├── components/             # Reusable UI components
│   │   ├── auth/               # Authentication components
│   │   │   ├── SignInForm.tsx
│   │   │   ├── SignUpForm.tsx
│   │   │   └── ProtectedRoute.tsx
│   │   ├── tasks/              # Task management components
│   │   │   ├── TaskList.tsx
│   │   │   ├── TaskItem.tsx
│   │   │   ├── TaskForm.tsx
│   │   │   ├── TaskEditForm.tsx
│   │   │   └── DeleteConfirmDialog.tsx
│   │   └── ui/                 # Generic UI components
│   │       ├── Button.tsx
│   │       ├── Input.tsx
│   │       ├── LoadingSpinner.tsx
│   │       └── ErrorMessage.tsx
│   ├── lib/                    # Utilities and helpers
│   │   ├── api/                # API client
│   │   │   ├── client.ts       # Base API client with JWT handling
│   │   │   └── tasks.ts        # Task-specific API methods
│   │   ├── auth/               # Authentication utilities
│   │   │   ├── better-auth.ts  # Better Auth configuration
│   │   │   └── session.ts      # Session management helpers
│   │   └── utils/              # General utilities
│   │       ├── validation.ts   # Form validation helpers
│   │       └── errors.ts       # Error handling utilities
│   ├── types/                  # TypeScript type definitions
│   │   ├── task.ts             # Task entity types
│   │   ├── user.ts             # User entity types
│   │   └── api.ts              # API request/response types
│   └── styles/                 # Global styles
│       └── globals.css         # Tailwind/global CSS
├── public/                     # Static assets
│   └── favicon.ico
├── .env.local.example          # Environment variable template
├── next.config.js              # Next.js configuration
├── tailwind.config.js          # Tailwind CSS configuration
├── tsconfig.json               # TypeScript configuration
└── package.json                # Dependencies

tests/                          # Test files (mirrors src structure)
├── components/
│   ├── auth/
│   └── tasks/
└── lib/
    └── api/
```

**Structure Decision**: Selected web application structure (Option 2 from template) with frontend-only implementation. The frontend directory contains a complete Next.js 16+ App Router application with clear separation of concerns:

- **app/**: Route-based organization using App Router with route groups for auth and protected pages
- **components/**: Feature-based component organization (auth, tasks, ui)
- **lib/**: Business logic and utilities (API client, auth helpers, validation)
- **types/**: Centralized TypeScript type definitions for type safety
- **tests/**: Test files mirroring source structure for easy navigation

This structure aligns with Next.js 16+ best practices and supports the component-driven architecture specified in the user's planning input.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No violations detected. All constitution principles are satisfied.

## Execution Phases

### Phase 1: Frontend Architecture Design

**Objective**: Establish the foundational structure and architectural patterns for the Next.js application.

**Tasks**:
- Define folder structure aligned with App Router conventions
- Separate public routes (sign-in, sign-up) from protected routes (dashboard)
- Establish layout hierarchy (root layout, auth layout, protected layout)
- Plan reusable component strategy (auth, tasks, ui components)
- Define API client abstraction with JWT handling

**Deliverables**:
- Project structure created in `frontend/` directory
- Route groups configured: `(auth)` and `(protected)`
- Layout files: `app/layout.tsx`, `app/(auth)/layout.tsx`, `app/(protected)/layout.tsx`
- Component directories: `components/auth/`, `components/tasks/`, `components/ui/`
- API client structure: `lib/api/client.ts`, `lib/api/tasks.ts`

**Acceptance Criteria**:
- Folder structure matches plan.md specification
- Route groups properly isolate authentication and protected pages
- Component organization supports feature-based development
- API client abstraction is centralized and reusable

---

### Phase 2: Better Auth UI Integration

**Objective**: Implement authentication pages and session management using Better Auth.

**Tasks**:
- Configure Better Auth with email/password provider
- Create sign-up page with form validation
- Create sign-in page with form validation
- Implement session persistence via httpOnly cookies
- Protect private routes with middleware
- Implement automatic redirect for unauthenticated users
- Validate login/logout flows

**Deliverables**:
- Better Auth configuration: `lib/auth/better-auth.ts`
- Sign-up page: `app/(auth)/sign-up/page.tsx`
- Sign-in page: `app/(auth)/sign-in/page.tsx`
- Auth context provider: `lib/auth/AuthProvider.tsx`
- Protected route middleware: `middleware.ts`
- Session management utilities: `lib/auth/session.ts`

**Acceptance Criteria**:
- Users can sign up with email and password (User Story 1, Scenario 1)
- Users can sign in with valid credentials (User Story 1, Scenario 2)
- Sessions persist across browser restarts within 24 hours (User Story 1, Scenario 3)
- Unauthenticated users are redirected to sign-in (User Story 1, Scenario 4)
- JWT tokens are stored securely in httpOnly cookies
- Sign-out clears session and redirects to sign-in page

---

### Phase 3: Secure API Client

**Objective**: Create a centralized API client that handles JWT injection, error handling, and type safety.

**Tasks**:
- Implement base API client class with fetch wrapper
- Automatically attach JWT token to all requests via Authorization header
- Handle token absence or expiration (401 responses)
- Standardize error handling for all HTTP status codes
- Implement type-safe request/response contracts
- Prevent duplicate request logic across components

**Deliverables**:
- API client implementation: `lib/api/client.ts`
- Task-specific API methods: `lib/api/tasks.ts`
- TypeScript type definitions: `types/api.ts`, `types/task.ts`, `types/user.ts`
- Error handling utilities: `lib/utils/errors.ts`

**Acceptance Criteria**:
- All API requests include JWT token in Authorization header (FR-004)
- 401 responses trigger re-authentication flow (FR-006, FR-042)
- Error responses are handled consistently (FR-039 to FR-044)
- API client is type-safe with TypeScript generics
- Network errors display user-friendly messages

---

### Phase 4: Task Dashboard Experience

**Objective**: Build the primary dashboard interface for viewing and managing tasks.

**Tasks**:
- Design dashboard layout with responsive grid/list
- Fetch and display user-scoped tasks from API
- Implement loading indicators during data fetch
- Support empty state when user has no tasks
- Ensure responsive behavior across mobile, tablet, desktop
- Order tasks by creation date (newest first)

**Deliverables**:
- Dashboard page: `app/(protected)/dashboard/page.tsx`
- Task list component: `components/tasks/TaskList.tsx`
- Task item component: `components/tasks/TaskItem.tsx`
- Loading spinner component: `components/ui/LoadingSpinner.tsx`
- Empty state component: `components/tasks/EmptyState.tsx`

**Acceptance Criteria**:
- Dashboard displays all user tasks ordered by creation date (User Story 2, Scenario 2)
- Loading indicator shown while fetching tasks (User Story 2, Scenario 3)
- Empty state message displayed when no tasks exist (User Story 2, Scenario 1)
- Dashboard is responsive on mobile (320px) and desktop (1920px) (User Story 2, Scenarios 4-5)
- API errors display user-friendly messages with retry option (User Story 2, Scenario 6)

---

### Phase 5: Task Interaction Flows

**Objective**: Implement CRUD operations for task management with validation and error handling.

**Tasks**:
- Build task creation form with title and description fields
- Implement client-side validation (title: 1-500 chars, description: max 5000 chars)
- Enable inline or modal-based task editing
- Implement delete confirmation dialog
- Add completion toggle with optimistic UI updates
- Refresh UI predictably after mutations

**Deliverables**:
- Task creation form: `components/tasks/TaskForm.tsx`
- Task edit form: `components/tasks/TaskEditForm.tsx`
- Delete confirmation dialog: `components/tasks/DeleteConfirmDialog.tsx`
- Form validation schemas: `lib/utils/validation.ts`
- UI components: `components/ui/Button.tsx`, `components/ui/Input.tsx`, `components/ui/ErrorMessage.tsx`

**Acceptance Criteria**:
- Users can create tasks with title and optional description (User Story 3, Scenarios 1-3)
- Form validation prevents invalid submissions (User Story 3, Scenarios 4-5)
- Users can edit existing tasks (User Story 4, Scenarios 1-2)
- Users can delete tasks with confirmation (User Story 5, Scenarios 1-2)
- Users can toggle task completion (User Story 6, Scenarios 1-2)
- Failed operations preserve user input and show error messages (User Stories 3-6, error scenarios)
- Optimistic UI updates provide instant feedback (FR-032)

---

### Phase 6: State Management Strategy

**Objective**: Implement lightweight state management using React hooks and Context API.

**Tasks**:
- Use Server Components for static content where appropriate
- Mark components with 'use client' only when needed
- Implement auth context for global session state
- Use component-local state for forms and UI state
- Ensure UI consistency after API operations
- Avoid unnecessary global state complexity

**Deliverables**:
- Auth context provider: `lib/auth/AuthProvider.tsx`
- Custom hooks: `lib/auth/useAuth.ts`, `lib/hooks/useTasks.ts`
- Server Components for static pages
- Client Components for interactive elements

**Acceptance Criteria**:
- Authentication state is accessible throughout the app
- Component state is properly scoped (local vs. global)
- Server Components used for performance optimization
- Client Components only used where interactivity is required
- State updates are predictable and consistent

---

### Phase 7: Responsiveness & Accessibility Foundations

**Objective**: Ensure the application is responsive and accessible across all devices and user needs.

**Tasks**:
- Apply mobile-first layout principles with Tailwind CSS
- Validate usability across breakpoints (320px, 768px, 1024px, 1440px+)
- Maintain readable typography and spacing
- Ensure interactive elements are accessible (keyboard navigation, ARIA labels)
- Implement minimum 44x44px touch targets on mobile
- Use semantic HTML elements

**Deliverables**:
- Tailwind CSS configuration: `tailwind.config.js`
- Global styles: `styles/globals.css`
- Responsive component implementations
- Accessibility attributes (ARIA labels, semantic HTML)

**Acceptance Criteria**:
- Application renders correctly on mobile (320px-767px) (FR-034)
- Application renders correctly on tablet (768px-1023px) (FR-035)
- Application renders correctly on desktop (1024px+) (FR-036)
- Typography scales appropriately across screen sizes (FR-037)
- Interactive elements are touch-friendly on mobile (FR-038)
- Keyboard navigation works for all interactive elements
- Sufficient color contrast (WCAG AA minimum)

---

### Phase 8: Error & Session Handling

**Objective**: Implement comprehensive error handling and session management.

**Tasks**:
- Display meaningful error messages for all failure scenarios
- Handle API failures gracefully without breaking UI
- Detect unauthorized responses (401) and trigger re-authentication
- Implement session expiration detection
- Prevent broken UI states during errors
- Preserve user input when operations fail

**Deliverables**:
- Error handling utilities: `lib/utils/errors.ts`
- Error message component: `components/ui/ErrorMessage.tsx`
- Session expiration handler in API client
- Retry mechanisms for failed operations

**Acceptance Criteria**:
- User-friendly error messages displayed for all API failures (FR-039)
- Retry mechanisms available for failed operations (FR-040)
- User input preserved when operations fail (FR-041)
- 401 responses trigger re-authentication (FR-042)
- 404 responses show appropriate messages (FR-043)
- 500 responses show generic error messages (FR-044)
- Session expiration prompts re-authentication without losing context (User Story 1, Scenario 5)

---

### Phase 9: Integration Verification

**Objective**: Verify end-to-end integration between frontend, backend, and database.

**Tasks**:
- Confirm authenticated requests succeed with valid JWT
- Validate task lifecycle: UI → API → Database → UI
- Ensure strict user isolation in displayed data
- Test navigation flows between pages
- Verify environment configuration works across setups
- Run E2E tests for critical user journeys

**Deliverables**:
- E2E test suite: `tests/e2e/`
- Integration test scenarios
- Environment configuration validation
- Test documentation

**Acceptance Criteria**:
- All authenticated API requests succeed with valid JWT
- Task CRUD operations complete successfully end-to-end
- User data isolation is enforced (users only see their own tasks)
- Navigation between pages works correctly
- Environment variables are properly configured
- All 6 user stories pass acceptance scenarios
- E2E tests pass for critical user journeys

---

## Deliverables

### Documentation
- ✅ `plan.md`: This implementation plan
- ✅ `research.md`: Technology decisions and best practices
- ✅ `data-model.md`: Entity definitions and API contracts
- ✅ `quickstart.md`: Setup and development instructions
- ✅ `contracts/`: TypeScript API client and type definitions

### Source Code (to be created via `/sp.tasks` and `/sp.implement`)
- Frontend application in `frontend/` directory
- Authentication pages and components
- Task management components
- API client with JWT handling
- Responsive layouts and styles
- Test suite (unit, component, E2E)

### Configuration Files
- `package.json`: Dependencies and scripts
- `tsconfig.json`: TypeScript configuration
- `tailwind.config.js`: Tailwind CSS configuration
- `next.config.js`: Next.js configuration
- `.env.local.example`: Environment variable template

---

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation Strategy |
|------|--------|-------------|---------------------|
| **Token handling inconsistencies** | High - Users unable to access protected resources | Medium | Centralize API client logic, comprehensive testing of auth flows, clear error messages for token issues |
| **Tight coupling to backend responses** | Medium - Frontend breaks when backend changes | Medium | Use typed response contracts, version API endpoints, implement defensive parsing of responses |
| **Poor responsiveness** | High - Bad UX on mobile devices | Low | Mobile-first design validation early, test on real devices, use Tailwind responsive utilities consistently |
| **Authentication edge cases breaking UX** | High - Users locked out or lose work | Medium | Standardize redirect and session checks, preserve user input on errors, comprehensive error handling tests |
| **Better Auth compatibility issues** | High - Authentication doesn't work | Low | Research Better Auth Next.js 16 examples before implementation, have fallback to custom JWT implementation |
| **State management complexity** | Medium - Bugs from inconsistent state | Low | Start simple with Context API, refactor to React Query only if needed, clear state ownership rules |
| **Performance degradation** | Medium - Slow page loads, poor UX | Low | Use Next.js App Router optimizations, lazy load components, monitor bundle size, implement code splitting |

---

## Definition of Done

The feature is considered complete when ALL of the following criteria are met:

### Functional Requirements
- [ ] Users can sign up with email and password
- [ ] Users can sign in with valid credentials
- [ ] Protected routes enforce authentication and redirect unauthenticated users
- [ ] JWT tokens are automatically attached to every API request
- [ ] Users can view all their tasks in the dashboard
- [ ] Users can create new tasks with title and optional description
- [ ] Users can edit existing tasks
- [ ] Users can delete tasks with confirmation
- [ ] Users can toggle task completion status
- [ ] All 6 user stories (P1-P6) pass acceptance scenarios

### Technical Requirements
- [ ] Frontend integrates cleanly with backend API (feature 002)
- [ ] Authentication layer (feature 001) works correctly
- [ ] Interface is responsive across mobile, tablet, and desktop
- [ ] Errors do not break navigation or UI state
- [ ] Loading states are shown for all async operations
- [ ] Error messages are user-friendly and actionable
- [ ] Environment variables are properly configured
- [ ] TypeScript types are defined for all API contracts

### Quality Standards
- [ ] All constitution principles are satisfied
- [ ] Code follows Next.js 16+ best practices
- [ ] Components are properly organized by feature
- [ ] API client is centralized and type-safe
- [ ] Form validation works correctly
- [ ] Optimistic UI updates provide instant feedback
- [ ] Session management is secure (httpOnly cookies)
- [ ] User data isolation is enforced

### Testing
- [ ] Unit tests pass for utilities and helpers
- [ ] Component tests pass for all major components
- [ ] E2E tests pass for critical user journeys
- [ ] Manual testing completed for all user stories
- [ ] Responsive design validated on real devices
- [ ] Accessibility audit completed (WCAG AA minimum)

### Documentation
- [ ] Quickstart guide is complete and accurate
- [ ] API contracts are documented
- [ ] Environment variables are documented
- [ ] Setup instructions are clear and tested
- [ ] PHR created for planning session
- [ ] ADR created if architectural decisions were made

### Deployment Readiness
- [ ] Production build succeeds without errors
- [ ] Environment variables configured for production
- [ ] HTTPS enabled for production deployment
- [ ] CORS configured correctly in backend
- [ ] Security checklist completed
- [ ] Performance targets met (Lighthouse scores 90+)

---

## Post-Phase 1 Constitution Re-Check

*Re-evaluating constitution compliance after design phase completion.*

| Principle | Status | Evidence |
|-----------|--------|----------|
| **I. Spec-First Development** | ✅ PASS | All design artifacts (research.md, data-model.md, contracts/, quickstart.md) created before implementation. Ready for `/sp.tasks` to generate implementation tasks. |
| **II. Security by Design** | ✅ PASS | JWT tokens in httpOnly cookies, automatic token injection via API client, 401 handling triggers re-authentication, environment variables for secrets, no hardcoded credentials in design. |
| **III. Type-Safe Schemas** | ✅ PASS | TypeScript types defined in contracts/types.ts, Zod schemas for form validation, API client uses generics for type safety, Better Auth provides type-safe session management. |
| **IV. Clean Architecture** | ✅ PASS | Clear separation: app/ (routes), components/ (UI), lib/ (business logic), types/ (contracts). Frontend communicates with backend only via REST API. No business logic in frontend. |
| **V. Automation-First Workflow** | ✅ PASS | Plan generated via `/sp.plan`. Next step: `/sp.tasks` for task generation, then `/sp.implement` for execution. PHR will be created for this session. |
| **VI. Traceability** | ✅ PASS | All design decisions documented in research.md. API contracts match backend endpoints. Component structure maps to user stories. Execution phases align with functional requirements. |

**Gate Result**: ✅ ALL CHECKS PASS - Ready for Phase 2 Task Generation

---

## Next Steps

1. **Run `/sp.tasks`**: Generate detailed implementation tasks from this plan
2. **Run `/sp.implement`**: Execute tasks to build the frontend application
3. **Manual Testing**: Verify all user stories and acceptance scenarios
4. **Run `/sp.git.commit_pr`**: Commit changes and create pull request
5. **Deploy**: Deploy to production environment (Vercel or custom hosting)

---

## References

- **Specification**: [spec.md](./spec.md)
- **Research**: [research.md](./research.md)
- **Data Model**: [data-model.md](./data-model.md)
- **Quickstart**: [quickstart.md](./quickstart.md)
- **API Contracts**: [contracts/](./contracts/)
- **Backend API**: `backend/README.md` (feature 002-task-service)
- **Constitution**: `.specify/memory/constitution.md`
