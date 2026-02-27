---
id: 002
title: Frontend Web Application Planning
stage: plan
date: 2026-02-17
surface: agent
model: claude-sonnet-4-5
feature: 003-nextjs-frontend
branch: 003-nextjs-frontend
user: user
command: /sp.plan
labels: ["planning", "architecture", "nextjs", "better-auth", "api-client", "responsive-design", "typescript"]
links:
  spec: specs/003-nextjs-frontend/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/003-nextjs-frontend/plan.md
  - specs/003-nextjs-frontend/research.md
  - specs/003-nextjs-frontend/data-model.md
  - specs/003-nextjs-frontend/quickstart.md
  - specs/003-nextjs-frontend/contracts/types.ts
  - specs/003-nextjs-frontend/contracts/api-client.ts
  - CLAUDE.md
tests:
  - none
---

## Prompt

/sp.plan Frontend Web Application

Objective:
Design and implement a production-structured frontend that enables secure authentication, seamless API communication, and an intuitive task management workflow while remaining scalable and maintainable.

Architecture strategy:
Adopt a component-driven architecture using Next.js App Router with clear separation between UI components, authentication logic, and API client utilities.

Execution phases:

Phase 1 — Frontend Architecture Design
- Define folder structure aligned with App Router
- Separate public and protected routes
- Establish layout hierarchy
- Plan reusable component strategy
- Define API client abstraction

Phase 2 — Better Auth UI Integration
- Configure authentication pages (signup/signin)
- Ensure session persistence
- Protect private routes
- Implement automatic redirect for unauthenticated users
- Validate login/logout flows

Phase 3 — Secure API Client
- Create centralized request utility
- Automatically attach JWT token to headers
- Handle token absence or expiration
- Standardize error handling
- Prevent duplicate request logic across components

Phase 4 — Task Dashboard Experience
- Design primary dashboard layout
- Fetch and display user-scoped tasks
- Support empty states
- Implement loading indicators
- Ensure responsive grid/list behavior

Phase 5 — Task Interaction Flows
- Build task creation form with validation
- Enable inline or page-based editing
- Implement delete with confirmation pattern
- Add completion toggle with optimistic or safe updates
- Refresh UI predictably after mutations

Phase 6 — State Management Strategy
- Use server/client boundaries appropriately
- Avoid unnecessary global state
- Prefer lightweight patterns unless complexity demands otherwise
- Ensure UI consistency after API operations

Phase 7 — Responsiveness & Accessibility Foundations
- Apply mobile-first layout principles
- Validate usability across common breakpoints
- Maintain readable typography and spacing
- Ensure interactive elements are accessible

Phase 8 — Error & Session Handling
- Display meaningful error messages
- Handle API failures gracefully
- Detect unauthorized responses (401)
- Trigger re-authentication when needed
- Prevent broken UI states

Phase 9 — Integration Verification
- Confirm authenticated requests succeed
- Validate task lifecycle from UI → API → DB → UI
- Ensure strict user isolation in displayed data
- Test navigation flows
- Verify environment configuration works across setups

Deliverables:
- Frontend architecture documentation
- Auth-integrated UI
- Protected routing structure
- Centralized API client
- Responsive task dashboard
- Task CRUD interaction components
- Error-handling patterns
- Testing checklist
- Prompt and iteration records for hackathon review

Risks & mitigations:
- Risk: Token handling inconsistencies
  Mitigation: Centralize API client logic

- Risk: Tight coupling to backend responses
  Mitigation: Use typed response contracts

- Risk: Poor responsiveness
  Mitigation: Mobile-first design validation early

- Risk: Authentication edge cases breaking UX
  Mitigation: Standardize redirect and session checks

Definition of done:
- Users authenticate successfully
- Protected routes enforce login
- JWT is attached to every API request
- Users can fully manage tasks from the UI
- Interface is responsive and stable
- Errors do not break navigation
- Frontend integrates cleanly with Auth and Backend layers
- Entire frontend is implemented via spec-driven workflow

## Response snapshot

Successfully completed comprehensive architectural planning for Frontend Web Application (Next.js 16+) with 9 execution phases and complete design artifacts.

**Planning Artifacts Created**:

1. **plan.md** (147 lines):
   - Technical context with TypeScript 5.x, Next.js 16+, Better Auth, Tailwind CSS
   - Constitution check: All 6 principles PASS
   - Project structure with App Router organization
   - 9 detailed execution phases with tasks, deliverables, and acceptance criteria
   - Risk mitigation strategies
   - Definition of done with 40+ checklist items
   - Post-Phase 1 constitution re-check: All PASS

2. **research.md** (7 research areas):
   - Next.js 16+ App Router architecture (route groups, Server Components)
   - Better Auth integration with JWT (httpOnly cookies, token refresh)
   - API client architecture (centralized, type-safe, error handling)
   - Responsive design strategy (mobile-first, Tailwind CSS, breakpoints)
   - State management strategy (React hooks, Context API, optimistic UI)
   - Form validation strategy (React Hook Form, Zod schemas)
   - Testing strategy (Jest + RTL, Playwright E2E)
   - Technology stack summary table
   - Implementation priorities aligned with user stories P1-P6
   - Risk mitigation strategies

3. **data-model.md** (3 entities, 8 API contract types):
   - User entity (id, email, createdAt)
   - Task entity (id, userId, title, description, completed, timestamps)
   - Session entity (user, token, expiresAt)
   - Authentication API types (SignUp, SignIn requests/responses)
   - Task API types (Create, Update, Toggle, Delete, List)
   - Error response types (ApiError, UnauthorizedError, ApiRequestError)
   - Zod validation schemas for client-side validation
   - State management architecture (AuthContext, TaskState)
   - Data flow diagrams (authentication, task CRUD)
   - Security considerations (token handling, data isolation, input sanitization)

4. **contracts/types.ts** (TypeScript type definitions):
   - Entity interfaces (User, Task, Session)
   - Authentication API types (SignUpRequest/Response, SignInRequest/Response)
   - Task API types (CreateTaskRequest/Response, UpdateTaskRequest/Response, etc.)
   - Error types (ApiError, UnauthorizedError, ApiRequestError)
   - API client configuration interface

5. **contracts/api-client.ts** (Centralized API client):
   - ApiClient class with automatic JWT injection
   - Error handling for all HTTP status codes (401, 403, 404, 400, 500)
   - Type-safe request methods with generics
   - Authentication methods (signUp, signIn)
   - Task methods (getTasks, getTask, createTask, updateTask, toggleTaskCompletion, deleteTask)
   - Network error handling
   - Unauthorized callback for re-authentication

6. **quickstart.md** (Complete setup guide):
   - Prerequisites and environment setup
   - Environment variable configuration
   - Development workflow instructions
   - User journey walkthroughs (sign-up, sign-in, task management)
   - Testing instructions (unit, E2E, type-checking, linting)
   - API integration documentation
   - Troubleshooting guide (5 common issues with solutions)
   - Development tips (hot reload, debugging, code quality)
   - Performance optimization guidance
   - Deployment instructions (Vercel, custom hosting)
   - Security checklist (9 items)

7. **CLAUDE.md** (Updated agent context):
   - Added TypeScript 5.x with Next.js 16+ (App Router)
   - Added framework dependencies (React 18+, Better Auth, Tailwind CSS)
   - Added storage context (client-side session storage, JWT tokens)

**Architecture Decisions**:

1. **Next.js App Router**: Route groups `(auth)` and `(protected)` for clean URL structure, Server Components for performance
2. **Better Auth**: JWT token management with httpOnly cookies, 24-hour expiration, automatic refresh
3. **Centralized API Client**: Single source of truth for API communication, automatic JWT injection, consistent error handling
4. **Mobile-First Responsive Design**: Tailwind CSS with breakpoints (320px, 768px, 1024px, 1440px+)
5. **Lightweight State Management**: React Context for auth, component-local state for UI, no Redux/MobX
6. **Form Validation**: React Hook Form + Zod for type-safe validation
7. **Testing Strategy**: Jest + RTL for unit/component, Playwright for E2E

**Project Structure**:
- `frontend/src/app/`: App Router pages with route groups
- `frontend/src/components/`: Feature-based organization (auth, tasks, ui)
- `frontend/src/lib/`: API client, auth utilities, validation
- `frontend/src/types/`: TypeScript type definitions
- `frontend/tests/`: Test files mirroring source structure

**Execution Phases** (9 phases):
1. Frontend Architecture Design
2. Better Auth UI Integration
3. Secure API Client
4. Task Dashboard Experience
5. Task Interaction Flows
6. State Management Strategy
7. Responsiveness & Accessibility Foundations
8. Error & Session Handling
9. Integration Verification

**Constitution Compliance**:
- ✅ Spec-First Development: Spec completed before planning
- ✅ Security by Design: JWT in httpOnly cookies, environment variables for secrets
- ✅ Type-Safe Schemas: TypeScript 5.x, Zod validation, typed API contracts
- ✅ Clean Architecture: Frontend/backend separation, no business logic in frontend
- ✅ Automation-First: Using /sp.plan → /sp.tasks → /sp.implement workflow
- ✅ Traceability: All requirements map to user stories, API contracts documented

**Risk Mitigation**:
- Token handling: Centralized API client
- Backend coupling: Typed response contracts
- Responsiveness: Mobile-first validation
- Auth edge cases: Standardized redirect/session checks
- Better Auth compatibility: Research examples, fallback plan
- State complexity: Start simple, refactor if needed
- Performance: App Router optimizations, code splitting

**Definition of Done**: 40+ checklist items covering functional requirements, technical requirements, quality standards, testing, documentation, and deployment readiness.

## Outcome

- ✅ Impact: Complete architectural plan with 9 execution phases, 6 design artifacts, and comprehensive technology decisions for Next.js 16+ frontend integrating with FastAPI backend
- 🧪 Tests: No tests at planning stage - test strategy documented in research.md (Jest + RTL for unit/component, Playwright for E2E)
- 📁 Files: Created 7 files (plan.md, research.md, data-model.md, quickstart.md, contracts/types.ts, contracts/api-client.ts, updated CLAUDE.md)
- 🔁 Next prompts: Run `/sp.tasks` to generate implementation tasks from this plan, then `/sp.implement` to execute tasks
- 🧠 Reflection: Planning completed efficiently with comprehensive research covering 7 technology areas. All architecture decisions justified with rationale and alternatives considered. API contracts match backend endpoints from feature 002. Constitution check passed all 6 principles. Project structure aligns with Next.js 16+ best practices. Execution phases map directly to user stories P1-P6. Ready for task generation and implementation.

## Evaluation notes (flywheel)

- Failure modes observed: None - all planning artifacts created successfully with comprehensive coverage
- Graders run and results (PASS/FAIL): Constitution check PASS (all 6 principles satisfied), Post-Phase 1 re-check PASS (design artifacts complete and compliant)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Execute `/sp.tasks` to generate detailed implementation tasks with acceptance criteria, then validate task dependencies and ordering before implementation
