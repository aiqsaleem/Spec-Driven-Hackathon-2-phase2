<!--
================================================================================
SYNC IMPACT REPORT
================================================================================
Version Change: 1.0.0 → 2.0.0 (Major Architecture Shift)

Rationale: MAJOR version bump due to complete project redefinition from Todo app
to AI Chatbot with MCP Agent Architecture. This is a backward-incompatible change
affecting project purpose, technology stack, and core architectural principles.

Principles Modified:
- I. Spec-First Development → Enhanced with agent-driven workflow emphasis
- II. Security by Design → Expanded with stateless server and user isolation requirements
- III. Type-Safe Schemas → Retained with MCP tool schema validation added
- IV. Clean Architecture → Redefined around Chat API → Agent → MCP Tools → DB separation
- V. Automation-First → Retained, now includes MCP tool automation
- VI. Traceability → Retained with conversation persistence requirements

Principles Added:
- VII. Agent-Driven Task Management (MCP tools as primary interface)
- VIII. Stateless Server Design (no in-memory session state)
- IX. Tool-Only Data Mutation (agents use MCP tools, not direct DB access)
- X. Conversation Persistence (all messages stored and reconstructed)

Technology Stack Changes:
- Added: OpenAI Agents SDK, MCP SDK, OpenAI ChatKit
- Retained: FastAPI, SQLModel, Neon PostgreSQL, Better Auth (JWT)
- Removed: Next.js (replaced with OpenAI ChatKit)

Quality Standards Updated:
- API Design: Added MCP tool exposure requirements
- Data Integrity: Added conversation/message persistence requirements
- User Experience: Replaced UI responsiveness with natural language interaction

Templates Status:
✅ .specify/templates/spec-template.md - Compatible (user stories still apply)
✅ .specify/templates/plan-template.md - Compatible (constitution check mechanism intact)
✅ .specify/templates/tasks-template.md - Compatible (task organization unchanged)
✅ CLAUDE.md - Compatible (PHR and ADR workflows unchanged)

Follow-up Actions:
- Review existing features for compatibility with new architecture
- Update any feature-specific documentation referencing old stack
- Consider creating ADR for MCP architecture adoption

Generated: 2026-02-27
================================================================================
-->

# AI Chatbot with MCP Agent Architecture Constitution

## Core Principles

### I. Spec-First Development (NON-NEGOTIABLE)

No implementation work may begin without an approved specification and implementation plan. Every feature MUST follow the workflow: `/sp.specify` → `/sp.plan` → `/sp.tasks` → `/sp.implement`. This ensures requirements are clear, architecture is sound, and implementation is traceable. No manual coding is permitted outside this workflow.

**Rationale**: Prevents scope creep, reduces rework, and ensures all stakeholders align on requirements before code is written. Spec-driven development creates an audit trail from requirement to implementation and enables AI-driven automation.

### II. Agent-Driven Task Management

All task operations (create, read, update, delete, complete) MUST be exposed as MCP tools. The AI agent is the primary interface for task management. Users interact via natural language; the agent translates intent into tool calls. No direct database writes from agent code—all mutations go through MCP tools.

**Rationale**: MCP tools provide a clean abstraction layer that enforces business rules, enables testing, and creates an audit trail. Tool-based architecture allows the agent to be stateless and the system to be more maintainable.

### III. Stateless Server Design

The backend MUST NOT maintain in-memory session state. Each chat request MUST reconstruct the conversation from the database. All user context MUST be derived from the JWT token and database queries. No server-side caching of user data or conversation state.

**Rationale**: Stateless design enables horizontal scaling, simplifies deployment, and eliminates session synchronization issues. The system can restart without losing user context.

### IV. Strict User Isolation via JWT Authentication

JWT authentication is REQUIRED on all endpoints. The `user_id` in requests MUST match the verified token identity. Users can ONLY access their own conversations, messages, and tasks. Cross-user data access is strictly prohibited.

**Rationale**: Security vulnerabilities are costly to fix after deployment. User isolation prevents data breaches and unauthorized access. JWT tokens provide stateless authentication that scales horizontally.

### V. Tool-Only Data Mutation

The AI agent MUST NOT write directly to the database. All data mutations (task creation, updates, deletions) MUST go through MCP tools. Tools enforce validation, authorization, and business rules. Direct database access is reserved for read operations only.

**Rationale**: Centralizing mutations in tools ensures consistency, enables comprehensive logging, and makes the system easier to test and debug. Tools act as a contract between the agent and the data layer.

### VI. Conversation Persistence

All conversations and messages MUST be persisted in Neon PostgreSQL. Each chat request MUST reconstruct the conversation history from the database. Tool calls and their results MUST be logged and returned in API responses. No conversation data may be lost on server restart.

**Rationale**: Persistence enables users to resume conversations across sessions and devices. Logging tool calls creates an audit trail for debugging and compliance. Database-backed conversations are the source of truth.

### VII. Clean Architecture and Separation of Concerns

The system MUST maintain clear separation: Chat API → Agent → MCP Tools → Database. The frontend (OpenAI ChatKit) communicates only with the Chat API. The agent orchestrates tool calls but does not contain business logic. Tools encapsulate all business rules and data access.

**Rationale**: Separation enables independent testing, scaling, and deployment. Each layer has a single responsibility, making the system easier to understand and maintain.

### VIII. Type-Safe Schemas and Validation

All data models MUST use SQLModel for type-safe database schemas. MCP tool schemas MUST validate inputs and outputs. API contracts MUST validate requests and responses. Database migrations MUST be versioned and reversible.

**Rationale**: Type safety catches errors at development time rather than runtime. Schema validation prevents invalid data from entering the system, reducing bugs and data corruption.

### IX. Automation-First Workflow

All code MUST be generated through the Spec-Driven Development workflow using Claude Code. Manual coding outside the workflow is prohibited. All prompts, plans, and iterations MUST be documented in Prompt History Records (PHRs).

**Rationale**: Automation ensures consistency, reduces human error, and creates a complete audit trail. PHRs enable learning from past decisions and troubleshooting issues.

### X. Traceability and Documentation

Every feature MUST map back to requirements in spec.md. Architectural decisions MUST be documented in ADRs when significant. All API endpoints MUST follow RESTful conventions with meaningful HTTP status codes. Tool calls MUST be logged for debugging and audit purposes.

**Rationale**: Traceability enables impact analysis when requirements change. Documentation preserves institutional knowledge and accelerates onboarding. Logged tool calls provide visibility into agent behavior.

## Technology Stack Constraints

**Frontend**: OpenAI ChatKit
**Backend**: Python FastAPI
**AI Agent**: OpenAI Agents SDK
**MCP**: Official MCP SDK (for tool definitions and server)
**ORM**: SQLModel (required for type safety)
**Database**: Neon Serverless PostgreSQL
**Authentication**: Better Auth with JWT
**Shared Secret**: BETTER_AUTH_SECRET environment variable MUST be identical across frontend and backend

All technology choices MUST align with this stack. Deviations require explicit justification and ADR documentation. The OpenAI Agents SDK is the ONLY permitted agent framework. MCP tools are the ONLY permitted interface for data mutations.

## Quality Standards

### API Design

- RESTful conventions MUST be followed for HTTP endpoints
- Chat endpoint MUST accept conversation history and return agent response with tool calls
- All MCP tools MUST be exposed with clear schemas (input/output validation)
- Endpoints MUST use appropriate HTTP methods (GET, POST, PUT, DELETE)
- Status codes MUST be meaningful (200, 201, 400, 401, 403, 404, 500)
- Error responses MUST include actionable messages
- All protected endpoints MUST validate JWT tokens
- Tool call results MUST be included in API responses for transparency

### Data Integrity

- User data MUST be isolated by user_id from JWT token
- Conversations MUST be scoped to the authenticated user
- Messages MUST be linked to conversations with proper foreign keys
- Tasks MUST be scoped to the authenticated user
- Database constraints MUST enforce referential integrity
- Migrations MUST be tested for both upgrade and rollback
- No in-memory storage for persistent data (conversations, messages, tasks)
- Tool calls MUST be logged with timestamps and results

### User Experience

- Users MUST interact via natural language (no manual task forms)
- Agent MUST correctly interpret user intent and invoke appropriate tools
- Loading states MUST be shown during agent processing
- Error messages MUST be user-friendly and actionable
- Authentication state MUST persist across sessions
- Conversations MUST be resumable across requests and server restarts
- Tool execution results MUST be communicated clearly to users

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

**Version**: 2.0.0 | **Ratified**: 2026-02-16 | **Last Amended**: 2026-02-27
