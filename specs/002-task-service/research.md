# Research & Technical Decisions: Backend Task Service

**Feature**: 002-task-service
**Date**: 2026-02-16
**Status**: Completed

## Overview

This document captures technical research and architectural decisions made during the planning phase for the Backend Task Service feature. Each decision is documented with rationale and alternatives considered.

## Research Area 1: SQLModel User-Scoped Query Patterns

**Decision**: Implement user-scoped queries using SQLModel's `select()` with explicit `where()` clauses filtering by `user_id` in every query.

**Rationale**:
- SQLModel provides type-safe query construction that catches errors at development time
- Explicit filtering makes data isolation visible and auditable in code
- Consistent pattern can be enforced through code review and helper functions
- No implicit filtering reduces risk of accidentally exposing cross-user data

**Alternatives Considered**:
1. **Row-Level Security (RLS) in PostgreSQL**: Would enforce isolation at database level, but adds complexity to schema management and makes debugging harder. Rejected because explicit filtering is more transparent.
2. **Repository Pattern with Automatic Filtering**: Would hide filtering logic in a repository layer, but adds abstraction overhead. Rejected to maintain simplicity and follow constitution's clean architecture principle.
3. **SQLAlchemy Query Events**: Could automatically inject user_id filters, but introduces "magic" behavior that's hard to trace. Rejected for explicitness.

**Implementation Pattern**:
```python
# Every task query must include user_id filter
tasks = session.exec(
    select(Task).where(Task.user_id == current_user_id)
).all()
```

---

## Research Area 2: Neon PostgreSQL Indexing Strategy

**Decision**: Create composite index on `(user_id, id)` and single index on `user_id` for the tasks table.

**Rationale**:
- Most queries filter by user_id first, then optionally by task id
- Composite index `(user_id, id)` supports both single-task lookups and user task lists
- Single index on `user_id` optimizes list queries when not filtering by id
- Neon Serverless PostgreSQL supports standard PostgreSQL indexing
- Indexes improve query performance from O(n) table scan to O(log n) index lookup

**Alternatives Considered**:
1. **Single Index on ID Only**: Would not optimize user-scoped queries. Rejected because user_id filtering is mandatory for every query.
2. **Separate Indexes on user_id and id**: Would work but composite index is more efficient for combined lookups. Kept single user_id index for list queries.
3. **Full-Text Search Index**: Not needed for current requirements (no search functionality). Deferred for future enhancement.

**Implementation**:
```python
# In Task model
__table_args__ = (
    Index('ix_tasks_user_id', 'user_id'),
    Index('ix_tasks_user_id_id', 'user_id', 'id'),
)
```

---

## Research Area 3: FastAPI Dependency Injection for User Context

**Decision**: Reuse existing `get_current_user` dependency from authentication layer to extract user_id from JWT token.

**Rationale**:
- Authentication layer (feature 001) already implements JWT validation and user extraction
- Dependency injection pattern is idiomatic FastAPI
- Centralizes authentication logic in one place
- Returns user_id (UUID) which can be directly used in queries
- Automatically handles 401 errors for invalid/missing tokens

**Alternatives Considered**:
1. **Manual Token Extraction in Each Endpoint**: Would duplicate code and increase error risk. Rejected for DRY principle.
2. **Middleware-Based User Context**: Would require thread-local storage or context variables. Rejected because dependency injection is more explicit and testable.
3. **Custom Dependency for Task Endpoints**: Would duplicate authentication logic. Rejected to reuse existing infrastructure.

**Implementation Pattern**:
```python
from src.auth.dependencies import get_current_user

@router.get("/tasks")
def get_tasks(
    current_user_id: UUID = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    tasks = session.exec(
        select(Task).where(Task.user_id == current_user_id)
    ).all()
    return tasks
```

---

## Research Area 4: RESTful API Design Conventions

**Decision**: Follow standard REST conventions with resource-based URLs and appropriate HTTP methods.

**Rationale**:
- REST is industry standard and well-understood by developers
- Aligns with constitution requirement for RESTful conventions
- Consistent with existing authentication endpoints
- Supports future API versioning and documentation generation

**Endpoint Design**:
- `GET /api/tasks` - List all tasks for authenticated user
- `POST /api/tasks` - Create new task
- `GET /api/tasks/{task_id}` - Get single task
- `PUT /api/tasks/{task_id}` - Update task (full replacement)
- `PATCH /api/tasks/{task_id}` - Partial update (completion toggle)
- `DELETE /api/tasks/{task_id}` - Delete task

**HTTP Status Codes**:
- 200 OK - Successful GET, PUT, PATCH, DELETE
- 201 Created - Successful POST
- 400 Bad Request - Validation errors
- 401 Unauthorized - Missing/invalid authentication
- 403 Forbidden - Authenticated but not authorized (wrong user)
- 404 Not Found - Task doesn't exist
- 500 Internal Server Error - Server errors

**Alternatives Considered**:
1. **GraphQL**: More flexible but adds complexity. Rejected because REST is sufficient for CRUD operations.
2. **RPC-Style Endpoints** (e.g., `/createTask`): Less standard and harder to document. Rejected for REST conventions.
3. **Including user_id in URL** (e.g., `/api/users/{user_id}/tasks`): Redundant since user_id comes from JWT. Rejected to avoid confusion and potential security issues.

---

## Research Area 5: Alembic Migration Strategy

**Decision**: Create new migration `003_create_tasks_table.py` using Alembic's auto-generate feature with manual review.

**Rationale**:
- Alembic is already configured in the project (from auth layer)
- Auto-generate creates migration from SQLModel metadata
- Manual review ensures migration correctness and adds indexes
- Versioned migrations enable rollback if needed
- Alembic tracks applied migrations in database

**Migration Content**:
- Create `tasks` table with all columns
- Add foreign key constraint to `users.id`
- Create indexes on `user_id` and `(user_id, id)`
- Include `upgrade()` and `downgrade()` functions

**Alternatives Considered**:
1. **Manual SQL Scripts**: More control but error-prone and not tracked. Rejected for Alembic's version management.
2. **SQLModel.metadata.create_all()**: Simple but doesn't support migrations or rollback. Rejected for production use.
3. **Separate Migration Tool** (e.g., Flyway): Would introduce new dependency. Rejected because Alembic is already configured.

---

## Research Area 6: Pytest Configuration for FastAPI

**Decision**: Use pytest with FastAPI's TestClient and in-memory SQLite database for integration tests.

**Rationale**:
- pytest is Python's standard testing framework
- FastAPI provides TestClient for simulating HTTP requests
- In-memory SQLite enables fast, isolated tests without external dependencies
- Fixtures can set up test database and authenticated users
- Tests can verify full request/response cycle including authentication

**Test Structure**:
```
tests/
├── conftest.py          # Shared fixtures (test client, test database, test users)
├── test_tasks_api.py    # Integration tests for endpoints
└── test_task_model.py   # Unit tests for Task model
```

**Alternatives Considered**:
1. **Testing Against Real Neon Database**: Slower and requires network. Rejected for test isolation and speed.
2. **unittest Framework**: Less feature-rich than pytest. Rejected for pytest's fixtures and parametrization.
3. **Manual Testing Only**: Insufficient for verifying data isolation. Rejected for automated regression testing.

---

## Research Area 7: Database Connection Error Handling

**Decision**: Implement try-except blocks around database operations with appropriate HTTP error responses. Rely on SQLModel/SQLAlchemy connection pooling for resilience.

**Rationale**:
- Database errors should return 500 Internal Server Error to client
- Connection pooling automatically retries transient failures
- Explicit error handling prevents stack traces from leaking to clients
- Logging captures errors for debugging

**Error Handling Pattern**:
```python
try:
    task = session.exec(
        select(Task).where(Task.id == task_id, Task.user_id == user_id)
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
except SQLAlchemyError as e:
    logger.error(f"Database error: {e}")
    raise HTTPException(status_code=500, detail="Internal server error")
```

**Alternatives Considered**:
1. **Global Exception Handler**: Could catch all database errors centrally, but less granular control. Kept as option for future enhancement.
2. **Circuit Breaker Pattern**: Overkill for current scale. Deferred for future if needed.
3. **Retry Logic in Application**: SQLAlchemy already handles this. Rejected to avoid duplication.

---

## Research Area 8: Concurrent Modification Handling

**Decision**: Accept PostgreSQL's default READ COMMITTED isolation level with "last write wins" semantics. Document behavior and defer optimistic locking to future enhancement.

**Rationale**:
- Task updates are infrequent and typically single-user
- READ COMMITTED prevents dirty reads and ensures consistency
- Last write wins is acceptable for task management use case
- Optimistic locking (version field) adds complexity without clear benefit
- Can be added later if concurrent conflicts become an issue

**Behavior**:
- If two users update the same task simultaneously, the second write overwrites the first
- No data corruption occurs due to transaction isolation
- `updated_at` timestamp reflects the last modification time

**Alternatives Considered**:
1. **Optimistic Locking with Version Field**: Adds `version` column and checks before update. Rejected as premature optimization.
2. **Pessimistic Locking with SELECT FOR UPDATE**: Would lock rows during read. Rejected because it reduces concurrency and isn't needed for current use case.
3. **SERIALIZABLE Isolation Level**: Strongest isolation but impacts performance. Rejected as overkill for task management.

---

## Summary of Key Decisions

| Area | Decision | Impact |
|------|----------|--------|
| Query Pattern | Explicit user_id filtering in all queries | High - ensures data isolation |
| Indexing | Composite (user_id, id) + single user_id indexes | Medium - optimizes query performance |
| Authentication | Reuse get_current_user dependency | High - maintains consistency with auth layer |
| API Design | Standard REST with resource URLs | Medium - follows industry conventions |
| Migrations | Alembic with auto-generate + manual review | Medium - enables schema versioning |
| Testing | pytest + TestClient + SQLite | High - enables automated testing |
| Error Handling | Try-except with HTTP error responses | Medium - improves reliability |
| Concurrency | READ COMMITTED + last write wins | Low - acceptable for current use case |

## Technology Stack Confirmation

All decisions align with the constitution's technology stack constraints:

- ✅ **Backend**: Python FastAPI
- ✅ **ORM**: SQLModel (required for type safety)
- ✅ **Database**: Neon Serverless PostgreSQL
- ✅ **Authentication**: JWT (from existing auth layer)
- ✅ **Testing**: pytest (Python standard)

No deviations from mandated stack. No ADR required.

## Open Questions

None. All research areas resolved with concrete decisions.

## Next Steps

Proceed to Phase 1: Generate design artifacts (data-model.md, contracts/, quickstart.md)
