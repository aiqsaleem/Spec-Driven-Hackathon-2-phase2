# Quickstart Guide: Backend Task Service

**Feature**: 002-task-service
**Date**: 2026-02-16
**Audience**: Developers, QA engineers, and integration testers

## Overview

This guide provides practical scenarios for testing and integrating the Backend Task Service. Each scenario demonstrates a complete user journey from authentication to task management.

## Prerequisites

- Backend server running on `http://localhost:8000`
- Valid JWT authentication token (obtained from `/api/auth/sign-in`)
- HTTP client (curl, Postman, or similar)
- PostgreSQL database with migrations applied

## Authentication Setup

All task endpoints require a valid JWT token. Obtain one by signing in:

```bash
# Sign in to get JWT token
curl -X POST http://localhost:8000/api/auth/sign-in \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'

# Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}

# Use this token in all subsequent requests:
export TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

## Scenario 1: Create and View Tasks (User Story P1 + P2)

**Goal**: Create multiple tasks and retrieve the task list.

**Steps**:

1. **Create first task**:
```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries",
    "description": "Milk, eggs, bread"
  }'

# Expected: 201 Created
# Response includes task with id, user_id, completed=false, timestamps
```

2. **Create second task (no description)**:
```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Finish project report"
  }'

# Expected: 201 Created
```

3. **List all tasks**:
```bash
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN"

# Expected: 200 OK
# Response: Array of 2 tasks, ordered by created_at (newest first)
```

**Validation**:
- ✅ Both tasks appear in the list
- ✅ Each task has unique id
- ✅ Both tasks have same user_id (from JWT)
- ✅ First task has description, second has null description
- ✅ Both tasks have completed=false

---

## Scenario 2: Mark Task Complete (User Story P3)

**Goal**: Toggle task completion status.

**Steps**:

1. **Get task ID from list** (use ID from Scenario 1):
```bash
TASK_ID="550e8400-e29b-41d4-a716-446655440000"
```

2. **Mark task as complete**:
```bash
curl -X PATCH http://localhost:8000/api/tasks/$TASK_ID/complete \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "completed": true
  }'

# Expected: 200 OK
# Response: Task with completed=true, updated_at changed
```

3. **Verify completion status**:
```bash
curl -X GET http://localhost:8000/api/tasks/$TASK_ID \
  -H "Authorization: Bearer $TOKEN"

# Expected: 200 OK
# Response: Task with completed=true
```

4. **Toggle back to incomplete**:
```bash
curl -X PATCH http://localhost:8000/api/tasks/$TASK_ID/complete \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "completed": false
  }'

# Expected: 200 OK
# Response: Task with completed=false
```

**Validation**:
- ✅ Completion status toggles correctly
- ✅ updated_at timestamp changes with each toggle
- ✅ Other fields (title, description) remain unchanged

---

## Scenario 3: Update Task Details (User Story P4)

**Goal**: Modify task title and description.

**Steps**:

1. **Update task with new title and description**:
```bash
curl -X PUT http://localhost:8000/api/tasks/$TASK_ID \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries and cook dinner",
    "description": "Milk, eggs, bread, chicken, vegetables",
    "completed": false
  }'

# Expected: 200 OK
# Response: Task with updated title and description
```

2. **Verify update**:
```bash
curl -X GET http://localhost:8000/api/tasks/$TASK_ID \
  -H "Authorization: Bearer $TOKEN"

# Expected: 200 OK
# Response: Task with new title and description
```

**Validation**:
- ✅ Title updated correctly
- ✅ Description updated correctly
- ✅ updated_at timestamp changed
- ✅ id and user_id remain unchanged
- ✅ created_at remains unchanged

---

## Scenario 4: Delete Task (User Story P5)

**Goal**: Permanently remove a task.

**Steps**:

1. **Delete task**:
```bash
curl -X DELETE http://localhost:8000/api/tasks/$TASK_ID \
  -H "Authorization: Bearer $TOKEN"

# Expected: 200 OK
# Response: {"message": "Task deleted successfully"}
```

2. **Verify deletion**:
```bash
curl -X GET http://localhost:8000/api/tasks/$TASK_ID \
  -H "Authorization: Bearer $TOKEN"

# Expected: 404 Not Found
# Response: {"error": "Not found", "detail": "Task not found"}
```

3. **Verify task not in list**:
```bash
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN"

# Expected: 200 OK
# Response: Array without the deleted task
```

**Validation**:
- ✅ Task is permanently removed
- ✅ Subsequent access returns 404
- ✅ Task does not appear in list

---

## Scenario 5: Data Isolation Testing (Security)

**Goal**: Verify users cannot access other users' tasks.

**Setup**: Create two users and obtain separate tokens:

```bash
# User 1
curl -X POST http://localhost:8000/api/auth/sign-in \
  -H "Content-Type: application/json" \
  -d '{"email": "user1@example.com", "password": "password1"}'
export TOKEN1="<user1_token>"

# User 2
curl -X POST http://localhost:8000/api/auth/sign-in \
  -H "Content-Type: application/json" \
  -d '{"email": "user2@example.com", "password": "password2"}'
export TOKEN2="<user2_token>"
```

**Steps**:

1. **User 1 creates a task**:
```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN1" \
  -H "Content-Type: application/json" \
  -d '{"title": "User 1 task"}'

# Save task ID
USER1_TASK_ID="<returned_id>"
```

2. **User 2 attempts to access User 1's task**:
```bash
curl -X GET http://localhost:8000/api/tasks/$USER1_TASK_ID \
  -H "Authorization: Bearer $TOKEN2"

# Expected: 404 Not Found (task doesn't exist for User 2)
```

3. **User 2 attempts to update User 1's task**:
```bash
curl -X PUT http://localhost:8000/api/tasks/$USER1_TASK_ID \
  -H "Authorization: Bearer $TOKEN2" \
  -H "Content-Type: application/json" \
  -d '{"title": "Hacked!", "completed": false}'

# Expected: 404 Not Found
```

4. **User 2 attempts to delete User 1's task**:
```bash
curl -X DELETE http://localhost:8000/api/tasks/$USER1_TASK_ID \
  -H "Authorization: Bearer $TOKEN2"

# Expected: 404 Not Found
```

5. **User 2 lists their tasks**:
```bash
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN2"

# Expected: 200 OK
# Response: Empty array (User 2 has no tasks)
```

**Validation**:
- ✅ User 2 cannot see User 1's tasks
- ✅ User 2 cannot modify User 1's tasks
- ✅ User 2 cannot delete User 1's tasks
- ✅ Each user sees only their own tasks

---

## Scenario 6: Validation Error Handling

**Goal**: Verify proper error responses for invalid input.

**Test Cases**:

1. **Empty title**:
```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": ""}'

# Expected: 400 Bad Request
# Response: {"error": "Validation error", "detail": "Title cannot be empty"}
```

2. **Missing title**:
```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"description": "No title provided"}'

# Expected: 400 Bad Request
```

3. **Title too long** (>500 characters):
```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"title\": \"$(python3 -c 'print("a" * 501)')\"}"

# Expected: 400 Bad Request
```

4. **Invalid JSON**:
```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{title: "Missing quotes"}'

# Expected: 400 Bad Request
```

**Validation**:
- ✅ All invalid requests return 400 status
- ✅ Error messages are descriptive
- ✅ No tasks are created for invalid requests

---

## Scenario 7: Authentication Error Handling

**Goal**: Verify proper error responses for authentication issues.

**Test Cases**:

1. **Missing token**:
```bash
curl -X GET http://localhost:8000/api/tasks

# Expected: 401 Unauthorized
# Response: {"error": "Unauthorized", "detail": "Missing authentication token"}
```

2. **Invalid token**:
```bash
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer invalid_token_here"

# Expected: 401 Unauthorized
# Response: {"error": "Unauthorized", "detail": "Invalid or expired token"}
```

3. **Expired token** (if token has expired):
```bash
curl -X GET http://localhost:8000/api/tasks \
  -H "Authorization: Bearer $EXPIRED_TOKEN"

# Expected: 401 Unauthorized
```

**Validation**:
- ✅ All unauthenticated requests return 401 status
- ✅ No data is exposed without valid authentication

---

## Scenario 8: Complete User Journey (All User Stories)

**Goal**: Execute all user stories in sequence to verify end-to-end functionality.

**Steps**:

1. Sign in and get token
2. Create 3 tasks (P1)
3. List all tasks (P2)
4. Mark one task complete (P3)
5. Update another task's details (P4)
6. Delete the third task (P5)
7. List tasks again to verify final state

**Expected Final State**:
- 2 tasks remain
- 1 task is completed
- 1 task has updated details
- All operations completed successfully

---

## Integration Testing Checklist

Use this checklist to verify the implementation:

### Functional Requirements
- [ ] FR-001: Users can create tasks with title and optional description
- [ ] FR-002: Tasks are automatically associated with authenticated user
- [ ] FR-003: Users can retrieve list of their tasks
- [ ] FR-004: Users can only access their own tasks (data isolation)
- [ ] FR-005: Users can toggle task completion status
- [ ] FR-006: Users can update task title and description
- [ ] FR-007: Users can permanently delete tasks
- [ ] FR-008: Empty titles are rejected
- [ ] FR-009: Cross-user access attempts are rejected
- [ ] FR-010: All task data persists to database
- [ ] FR-011: Appropriate HTTP status codes returned
- [ ] FR-012: Malformed requests are rejected
- [ ] FR-013: Timestamps are maintained correctly
- [ ] FR-014: All endpoints require valid authentication

### Success Criteria
- [ ] SC-001: Task creation completes in <5 seconds
- [ ] SC-002: No cross-user data access possible
- [ ] SC-003: Operations complete in <500ms
- [ ] SC-004: System handles 100+ concurrent operations
- [ ] SC-005: 100% of invalid requests rejected
- [ ] SC-006: No data loss during normal operations
- [ ] SC-007: All user stories functional in single session
- [ ] SC-008: Data integrity maintained

### Edge Cases
- [ ] Extremely long titles/descriptions handled correctly
- [ ] Concurrent updates don't cause data corruption
- [ ] Deleted tasks return 404 on subsequent access
- [ ] Database connection failures return 500
- [ ] Malformed JSON rejected with 400
- [ ] Special characters and Unicode handled correctly

---

## Performance Testing

### Load Test Example (using Apache Bench)

```bash
# Test task list endpoint with 100 concurrent requests
ab -n 1000 -c 100 -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/tasks

# Expected: All requests complete in <500ms average
```

### Database Query Performance

```sql
-- Verify indexes are being used
EXPLAIN ANALYZE
SELECT * FROM tasks
WHERE user_id = '123e4567-e89b-12d3-a456-426614174000';

-- Expected: Index Scan using ix_tasks_user_id
```

---

## Troubleshooting

### Common Issues

**Issue**: 401 Unauthorized on all requests
- **Cause**: Invalid or expired JWT token
- **Solution**: Sign in again to get fresh token

**Issue**: 404 Not Found for existing task
- **Cause**: Task belongs to different user
- **Solution**: Verify user_id in task matches authenticated user

**Issue**: 500 Internal Server Error
- **Cause**: Database connection issue
- **Solution**: Check DATABASE_URL in .env, verify database is running

**Issue**: 400 Bad Request on create
- **Cause**: Validation error (empty title, too long, etc.)
- **Solution**: Check request payload matches schema requirements

---

## Next Steps

After completing these scenarios:

1. Run automated integration tests: `pytest tests/test_tasks_api.py`
2. Review implementation against specification
3. Verify all acceptance criteria from spec.md
4. Proceed to frontend integration
5. Deploy to staging environment for end-to-end testing
