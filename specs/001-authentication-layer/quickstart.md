# Quickstart Guide: Authentication & Identity Layer

**Feature**: Authentication & Identity Layer
**Date**: 2026-02-16
**Purpose**: Guide for understanding and implementing the authentication flow

## Overview

This feature implements a secure, stateless authentication system that bridges Better Auth (Next.js frontend) with FastAPI backend using JWT tokens. Users can register, sign in, and access protected resources with automatic token-based authentication.

## Architecture Flow

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   Browser   │         │   Next.js    │         │   FastAPI   │
│             │         │  (Frontend)  │         │  (Backend)  │
└──────┬──────┘         └──────┬───────┘         └──────┬──────┘
       │                       │                        │
       │  1. Sign Up/Sign In   │                        │
       ├──────────────────────>│                        │
       │                       │                        │
       │                       │  2. Create User/       │
       │                       │     Verify Credentials │
       │                       ├───────────────────────>│
       │                       │                        │
       │                       │  3. Return JWT Token   │
       │                       │<───────────────────────┤
       │                       │                        │
       │  4. Store in Cookie   │                        │
       │<──────────────────────┤                        │
       │                       │                        │
       │  5. Access Protected  │                        │
       │     Resource          │                        │
       ├──────────────────────>│                        │
       │                       │                        │
       │                       │  6. API Request with   │
       │                       │     Authorization:     │
       │                       │     Bearer <token>     │
       │                       ├───────────────────────>│
       │                       │                        │
       │                       │  7. Verify JWT         │
       │                       │     Signature          │
       │                       │                        │
       │                       │  8. Extract user_id    │
       │                       │     from token         │
       │                       │                        │
       │                       │  9. Query user's data  │
       │                       │     (filtered by       │
       │                       │     user_id)           │
       │                       │                        │
       │                       │ 10. Return data        │
       │                       │<───────────────────────┤
       │                       │                        │
       │ 11. Display to user   │                        │
       │<──────────────────────┤                        │
       │                       │                        │
```

## Authentication Flow Details

### 1. User Registration

**User Action**: New user visits registration page and submits email + password

**Frontend (Next.js)**:
- Validate email format and password requirements
- Call Better Auth registration API
- Better Auth creates user in database with hashed password
- Better Auth issues JWT token with user_id and email claims
- Store token in httpOnly cookie

**Backend (FastAPI)**:
- Receive registration request (if using backend registration)
- Validate email uniqueness
- Hash password with bcrypt (12 rounds)
- Create User record in database
- Return success response

**Result**: User account created, JWT token issued and stored

### 2. User Sign In

**User Action**: Existing user visits sign-in page and submits credentials

**Frontend (Next.js)**:
- Call Better Auth sign-in API
- Better Auth verifies email exists and password matches hash
- Better Auth issues JWT token
- Store token in httpOnly cookie

**Backend (FastAPI)**:
- Receive sign-in request (if using backend sign-in)
- Query user by email
- Verify password hash with bcrypt
- Generate JWT token with PyJWT
- Return token and user info

**Result**: User authenticated, JWT token issued and stored

### 3. Accessing Protected Resources

**User Action**: Authenticated user navigates to protected page (e.g., task list)

**Frontend (Next.js)**:
- API client retrieves token from Better Auth
- Attach `Authorization: Bearer <token>` header to request
- Send request to FastAPI backend

**Backend (FastAPI)**:
- Authentication middleware extracts token from header
- Verify JWT signature using BETTER_AUTH_SECRET
- Decode token and extract user_id from `sub` claim
- Check token expiry (reject if expired)
- Inject user_id into request context
- Route handler receives authenticated user_id
- Query database with user_id filter
- Return only user's own data

**Result**: User sees their own data, other users' data is inaccessible

### 4. Token Expiry Handling

**Scenario**: User's token expires after 24 hours

**Frontend (Next.js)**:
- API request returns 401 Unauthorized
- API client detects 401 response
- Redirect user to sign-in page
- User re-authenticates to get new token

**Backend (FastAPI)**:
- JWT verification detects expired token
- Return 401 with error message
- No data returned

**Result**: User must re-authenticate to continue

## JWT Token Structure

**Header**:
```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

**Payload (Claims)**:
```json
{
  "sub": "550e8400-e29b-41d4-a716-446655440000",  // User ID
  "email": "user@example.com",                     // User email
  "iat": 1708084800,                               // Issued at (Unix timestamp)
  "exp": 1708171200                                // Expires at (iat + 24 hours)
}
```

**Signature**:
```
HMACSHA256(
  base64UrlEncode(header) + "." + base64UrlEncode(payload),
  BETTER_AUTH_SECRET
)
```

## Security Guarantees

### 1. Token Integrity
- JWT signature prevents tampering
- Backend verifies signature before trusting claims
- Modified tokens are rejected with 401

### 2. User Data Isolation
- All queries filtered by user_id from token
- Users cannot access other users' data
- Ownership verified before updates/deletes

### 3. Token Expiry
- Tokens expire after 24 hours
- Expired tokens rejected with 401
- Users must re-authenticate

### 4. Secret Management
- BETTER_AUTH_SECRET stored in environment variables
- Never committed to version control
- Same secret used in frontend and backend

### 5. Password Security
- Passwords hashed with bcrypt (12 rounds)
- Never stored or transmitted in plaintext
- Hash verification on sign-in

### 6. Stateless Architecture
- No session storage required
- Horizontal scaling supported
- Backend remains stateless

## API Endpoints

### Authentication Endpoints (Public)

**POST /auth/register**
- Create new user account
- Request: `{ email, password }`
- Response: `{ message, user_id }`
- Status: 201 Created, 400 Bad Request, 409 Conflict

**POST /auth/sign-in**
- Authenticate user and get token
- Request: `{ email, password }`
- Response: `{ token, user_id, email, expires_at }`
- Status: 200 OK, 401 Unauthorized

**GET /auth/verify**
- Verify token validity
- Headers: `Authorization: Bearer <token>`
- Response: `{ valid, user_id, email }`
- Status: 200 OK, 401 Unauthorized

### Task Endpoints (Protected)

**GET /tasks**
- Get all tasks for authenticated user
- Headers: `Authorization: Bearer <token>`
- Query: `?completed=true/false` (optional)
- Response: `[{ id, user_id, title, description, completed, created_at, updated_at }]`
- Status: 200 OK, 401 Unauthorized

**POST /tasks**
- Create new task
- Headers: `Authorization: Bearer <token>`
- Request: `{ title, description? }`
- Response: `{ id, user_id, title, description, completed, created_at, updated_at }`
- Status: 201 Created, 400 Bad Request, 401 Unauthorized

**GET /tasks/{task_id}**
- Get specific task (must belong to user)
- Headers: `Authorization: Bearer <token>`
- Response: `{ id, user_id, title, description, completed, created_at, updated_at }`
- Status: 200 OK, 401 Unauthorized, 404 Not Found

**PUT /tasks/{task_id}**
- Update task (must belong to user)
- Headers: `Authorization: Bearer <token>`
- Request: `{ title?, description?, completed? }`
- Response: `{ id, user_id, title, description, completed, created_at, updated_at }`
- Status: 200 OK, 400 Bad Request, 401 Unauthorized, 404 Not Found

**DELETE /tasks/{task_id}**
- Delete task (must belong to user)
- Headers: `Authorization: Bearer <token>`
- Response: No content
- Status: 204 No Content, 401 Unauthorized, 404 Not Found

## Environment Configuration

### Frontend (.env.local)

```bash
# Better Auth Configuration
BETTER_AUTH_SECRET=<generate-strong-random-secret-32-chars-minimum>
BETTER_AUTH_URL=http://localhost:3000

# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Backend (.env)

```bash
# Authentication
BETTER_AUTH_SECRET=<same-secret-as-frontend>

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/todo_db

# Environment
ENVIRONMENT=development
```

**CRITICAL**: BETTER_AUTH_SECRET must be identical in both frontend and backend.

## Testing the Flow

### 1. Test Registration

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123"}'
```

Expected: 201 Created with user_id

### 2. Test Sign In

```bash
curl -X POST http://localhost:8000/auth/sign-in \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"SecurePass123"}'
```

Expected: 200 OK with JWT token

### 3. Test Protected Endpoint

```bash
TOKEN="<token-from-sign-in>"

curl -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $TOKEN"
```

Expected: 200 OK with empty array (no tasks yet)

### 4. Test Create Task

```bash
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test task","description":"Testing authentication"}'
```

Expected: 201 Created with task details

### 5. Test User Isolation

```bash
# Sign in as different user
curl -X POST http://localhost:8000/auth/sign-in \
  -H "Content-Type: application/json" \
  -d '{"email":"other@example.com","password":"SecurePass123"}'

# Try to access first user's tasks
TOKEN2="<token-from-second-user>"
curl -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer $TOKEN2"
```

Expected: 200 OK with empty array (cannot see first user's tasks)

### 6. Test Expired Token

```bash
# Wait 24 hours or manually set short expiry for testing
curl -X GET http://localhost:8000/tasks \
  -H "Authorization: Bearer <expired-token>"
```

Expected: 401 Unauthorized with "Token has expired" error

## Common Issues and Solutions

### Issue: "Invalid token" error
**Cause**: Secret mismatch between frontend and backend
**Solution**: Verify BETTER_AUTH_SECRET is identical in both .env files

### Issue: "Token has expired" error
**Cause**: Token older than 24 hours
**Solution**: User must sign in again to get new token

### Issue: User can see other users' tasks
**Cause**: Missing user_id filter in database query
**Solution**: Always filter queries by authenticated user_id

### Issue: 401 on all protected endpoints
**Cause**: Token not being sent or middleware not configured
**Solution**: Check Authorization header and middleware setup

## Next Steps

After implementing this authentication layer:
1. Run `/sp.tasks` to generate implementation tasks
2. Execute tasks via `/sp.implement`
3. Test authentication flow end-to-end
4. Verify user data isolation
5. Deploy with production secrets
