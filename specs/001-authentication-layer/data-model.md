# Data Model: Authentication & Identity Layer

**Feature**: Authentication & Identity Layer
**Date**: 2026-02-16
**Purpose**: Define data entities, relationships, and validation rules for authentication system

## Entities

### User

**Description**: Represents a registered user account in the system. Each user can own multiple tasks and must authenticate to access protected resources.

**Attributes**:

| Attribute | Type | Constraints | Description |
|-----------|------|-------------|-------------|
| id | UUID | Primary Key, Auto-generated | Unique identifier for the user |
| email | String | Unique, Not Null, Max 255 chars | User's email address (used for sign-in) |
| password_hash | String | Not Null, Max 255 chars | Bcrypt-hashed password (never store plaintext) |
| created_at | DateTime | Not Null, Auto-generated | Timestamp when account was created |
| updated_at | DateTime | Not Null, Auto-updated | Timestamp of last account update |

**Validation Rules**:
- Email must be valid format (RFC 5322)
- Email must be unique across all users
- Password must meet requirements before hashing:
  - Minimum 8 characters
  - At least one uppercase letter
  - At least one lowercase letter
  - At least one number
- Password hash must use bcrypt with 12 salt rounds

**Relationships**:
- One User has many Tasks (one-to-many)
- User is the owner of all their tasks

**Indexes**:
- Primary index on `id`
- Unique index on `email` (for fast lookup during sign-in)
- Index on `created_at` (for analytics/reporting)

**State Transitions**:
- Created → Active (on successful registration)
- No deletion in this phase (out of scope)

---

### Task

**Description**: Represents a todo item owned by a specific user. Tasks are isolated by user_id to ensure data privacy.

**Attributes**:

| Attribute | Type | Constraints | Description |
|-----------|------|-------------|-------------|
| id | Integer | Primary Key, Auto-increment | Unique identifier for the task |
| user_id | UUID | Foreign Key (User.id), Not Null | Owner of this task |
| title | String | Not Null, Max 200 chars | Task title/summary |
| description | String | Nullable, Max 2000 chars | Detailed task description |
| completed | Boolean | Not Null, Default False | Whether task is completed |
| created_at | DateTime | Not Null, Auto-generated | Timestamp when task was created |
| updated_at | DateTime | Not Null, Auto-updated | Timestamp of last task update |

**Validation Rules**:
- Title must not be empty or whitespace-only
- Title must be 200 characters or less
- Description is optional but limited to 2000 characters
- user_id must reference an existing User
- completed defaults to False on creation

**Relationships**:
- Many Tasks belong to one User (many-to-one)
- Task cannot exist without a User (cascade delete if user deleted in future)

**Indexes**:
- Primary index on `id`
- Index on `user_id` (critical for filtering user's tasks)
- Composite index on `(user_id, completed)` (for filtering completed/incomplete tasks)
- Index on `created_at` (for sorting by creation date)

**State Transitions**:
- Created → Active (on creation)
- Active → Completed (when user marks as done)
- Completed → Active (when user marks as incomplete)
- Active/Completed → Deleted (when user deletes task)

---

### Authentication Token (Virtual Entity)

**Description**: JWT token issued by Better Auth and verified by FastAPI. Not stored in database (stateless).

**JWT Claims**:

| Claim | Type | Description |
|-------|------|-------------|
| sub | String (UUID) | Subject - User ID |
| email | String | User's email address |
| iat | Integer (Unix timestamp) | Issued At - when token was created |
| exp | Integer (Unix timestamp) | Expiration - when token expires (iat + 24 hours) |
| iss | String | Issuer - "better-auth" (optional) |

**Validation Rules**:
- Token must be signed with BETTER_AUTH_SECRET
- Token must not be expired (current time < exp)
- Token must contain valid sub (user_id) claim
- Token signature must be verified before trusting claims

**Lifecycle**:
- Created: On successful sign-in
- Used: Attached to every protected API request
- Validated: On every protected endpoint access
- Expired: After 24 hours (configurable)
- Renewed: User must re-authenticate

---

## Entity Relationships Diagram

```
┌─────────────────┐
│      User       │
├─────────────────┤
│ id (PK)         │
│ email (UNIQUE)  │
│ password_hash   │
│ created_at      │
│ updated_at      │
└────────┬────────┘
         │
         │ 1:N (owns)
         │
         ▼
┌─────────────────┐
│      Task       │
├─────────────────┤
│ id (PK)         │
│ user_id (FK)    │◄─── Foreign Key to User.id
│ title           │
│ description     │
│ completed       │
│ created_at      │
│ updated_at      │
└─────────────────┘

Note: Authentication Token is not stored in database (stateless JWT)
```

## Database Schema (SQLModel)

### User Model

```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from uuid import UUID, uuid4

class User(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=255)
    password_hash: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### Task Model

```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from uuid import UUID

class Task(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", index=True)
    title: str = Field(max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

## Data Isolation Strategy

**Critical Security Requirement**: All task queries MUST filter by user_id from authenticated token.

**Pattern**:
```python
# ✅ CORRECT: Filter by authenticated user
def get_user_tasks(db: Session, user_id: UUID):
    return db.query(Task).filter(Task.user_id == user_id).all()

# ❌ WRONG: No user_id filter (security vulnerability)
def get_all_tasks(db: Session):
    return db.query(Task).all()  # Exposes all users' tasks!
```

**Enforcement Points**:
1. FastAPI dependency extracts user_id from JWT
2. All task endpoints receive user_id as parameter
3. All database queries include user_id filter
4. Ownership verification before updates/deletes

## Migration Strategy

**Initial Migration**:
1. Create `user` table with all columns and indexes
2. Create `task` table with all columns and indexes
3. Add foreign key constraint from `task.user_id` to `user.id`

**Rollback Plan**:
1. Drop `task` table (removes foreign key constraint)
2. Drop `user` table

**Future Migrations**:
- Add columns with ALTER TABLE
- Create indexes separately for performance
- Use Alembic for version control

## Data Retention

**User Data**:
- Retained indefinitely (no automatic deletion in this phase)
- Account deletion feature out of scope

**Task Data**:
- Retained indefinitely
- Soft delete pattern can be added in future (add `deleted_at` column)

## Performance Considerations

**Indexes**:
- `user.email` index enables fast sign-in lookups
- `task.user_id` index enables fast task filtering
- Composite `(user_id, completed)` index optimizes filtered queries

**Query Optimization**:
- Always use indexed columns in WHERE clauses
- Limit result sets with pagination (future enhancement)
- Use SELECT specific columns instead of SELECT *

**Scalability**:
- UUID for user.id enables distributed ID generation
- Integer for task.id provides sequential ordering
- No session storage enables horizontal scaling
