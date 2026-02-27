<!--
================================================================================
SYNC IMPACT REPORT
================================================================================
Version Change: [TEMPLATE] → 1.0.0 (Initial Ratification)

Principles Established:
- I. Spec-First Development (NON-NEGOTIABLE)
- II. Security by Design
- III. Type-Safe Schemas and Validation
- IV. Clean Architecture and Separation of Concerns
- V. Automation-First Workflow
- VI. Traceability and Documentation

Sections Added:
- Technology Stack Constraints
- Quality Standards (API Design, Data Integrity, User Experience)
- Development Workflow (Feature Development Lifecycle, PHRs, ADRs)
- Governance (Amendment Process, Compliance, Review Cadence)

Templates Status:
✅ .specify/templates/spec-template.md - Aligned (user stories, requirements structure)
✅ .specify/templates/plan-template.md - Aligned (constitution check section present)
✅ .specify/templates/tasks-template.md - Aligned (user story organization, test-first approach)
✅ CLAUDE.md - Aligned (references constitution for code standards)

Follow-up Actions:
- None required - all placeholders filled
- Constitution ready for use in feature development workflow

Generated: 2026-02-16
================================================================================
-->

# Todo Full-Stack Web Application Constitution

## Core Principles

### I. Spec-First Development (NON-NEGOTIABLE)

No implementation work may begin without an approved specification and implementation plan. Every feature MUST follow the workflow: `/sp.specify` → `/sp.plan` → `/sp.tasks` → `/sp.implement`. This ensures requirements are clear, architecture is sound, and implementation is traceable.

**Rationale**: Prevents scope creep, reduces rework, and ensures all stakeholders align on requirements before code is written. Spec-driven development creates an audit trail from requirement to implementation.

### II. Security by Design

Authentication and authorization MUST be enforced at every layer. All protected routes require valid JWT tokens. User data isolation is mandatory—users can only access their own resources. Secrets MUST be stored in environment variables, never hardcoded.

**Rationale**: Security vulnerabilities are costly to fix after deployment. Building security into the architecture from day one prevents data breaches and unauthorized access.

### III. Type-Safe Schemas and Validation

All data models MUST use SQLModel for type-safe database schemas. API contracts MUST validate inputs and outputs. Database migrations MUST be versioned and reversible.

**Rationale**: Type safety catches errors at development time rather than runtime. Schema validation prevents invalid data from entering the system, reducing bugs and data corruption.

### IV. Clean Architecture and Separation of Concerns

Frontend (Next.js) and backend (FastAPI) MUST remain independent services with clear API boundaries. Backend MUST be stateless. No business logic in the frontend; no presentation logic in the backend.

**Rationale**: Separation enables independent scaling, testing, and deployment. Stateless backends are easier to scale horizontally and recover from failures.

### V. Automation-First Workflow

All code MUST be generated through the Agentic Dev Stack workflow using Claude Code. Manual coding outside the workflow is prohibited. All prompts, plans, and iterations MUST be documented in Prompt History Records (PHRs).

**Rationale**: Automation ensures consistency, reduces human error, and creates a complete audit trail. PHRs enable learning from past decisions and troubleshooting issues.

### VI. Traceability and Documentation

Every feature MUST map back to requirements in spec.md. Architectural decisions MUST be documented in ADRs when significant. All API endpoints MUST follow RESTful conventions with meaningful HTTP status codes.

**Rationale**: Traceability enables impact analysis when requirements change. Documentation preserves institutional knowledge and accelerates onboarding.

## Technology Stack Constraints

**Frontend**: Next.js 16+ (App Router only)
**Backend**: Python FastAPI
**ORM**: SQLModel (required for type safety)
**Database**: Neon Serverless PostgreSQL
**Authentication**: Better Auth with JWT
**Shared Secret**: BETTER_AUTH_SECRET environment variable MUST be identical across frontend and backend

All technology choices MUST align with this stack. Deviations require explicit justification and ADR documentation.

## Quality Standards

### API Design

- RESTful conventions MUST be followed
- Endpoints MUST use appropriate HTTP methods (GET, POST, PUT, DELETE)
- Status codes MUST be meaningful (200, 201, 400, 401, 403, 404, 500)
- Error responses MUST include actionable messages
- All protected endpoints MUST validate JWT tokens

### Data Integrity

- User data MUST be isolated by user_id
- Database constraints MUST enforce referential integrity
- Migrations MUST be tested for both upgrade and rollback
- No in-memory storage for persistent data

### User Experience

- UI MUST be responsive (mobile, tablet, desktop)
- Loading states MUST be shown for async operations
- Error messages MUST be user-friendly
- Authentication state MUST persist across sessions

## Development Workflow

### Feature Development Lifecycle

1. **Specification** (`/sp.specify`): Define requirements, user stories, acceptance criteria
2. **Planning** (`/sp.plan`): Design architecture, data models, API contracts
3. **Task Generation** (`/sp.tasks`): Break down into testable, dependency-ordered tasks
4. **Implementation** (`/sp.implement`): Execute tasks via Claude Code
5. **Validation**: Verify against acceptance criteria from spec
6. **Documentation**: Create PHR and ADRs as needed

### Prompt History Records (PHRs)

PHRs MUST be created for:
- Implementation work (code changes, new features)
- Planning and architecture discussions
- Debugging sessions
- Spec, task, and plan creation
- Multi-step workflows

PHRs MUST NOT be created for:
- The `/sp.phr` command itself
- Trivial read-only queries

### Architectural Decision Records (ADRs)

ADRs MUST be created when decisions meet ALL three criteria:
- **Impact**: Long-term consequences (framework, data model, API, security, platform)
- **Alternatives**: Multiple viable options were considered
- **Scope**: Cross-cutting and influences system design

ADRs MUST NOT be auto-created. Agent MUST suggest: "📋 Architectural decision detected: [brief]. Document? Run `/sp.adr <title>`" and wait for user consent.

## Governance

### Amendment Process

1. Propose changes via `/sp.constitution` command
2. Version bump follows semantic versioning:
   - **MAJOR**: Backward-incompatible principle removals or redefinitions
   - **MINOR**: New principles or materially expanded guidance
   - **PATCH**: Clarifications, wording fixes, non-semantic refinements
3. Update dependent templates (spec, plan, tasks) for consistency
4. Document changes in Sync Impact Report
5. Commit with message: `docs: amend constitution to vX.Y.Z (description)`

### Compliance

- All PRs MUST verify compliance with constitution principles
- Complexity violations MUST be justified in plan.md Complexity Tracking table
- Constitution supersedes all other practices and conventions
- Refer to CLAUDE.md for runtime development guidance

### Review Cadence

- Constitution MUST be reviewed after every 5 features or quarterly (whichever comes first)
- Review MUST assess whether principles are being followed and remain relevant
- Outdated or unused principles MUST be removed or updated

**Version**: 1.0.0 | **Ratified**: 2026-02-16 | **Last Amended**: 2026-02-16
