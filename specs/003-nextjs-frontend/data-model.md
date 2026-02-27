# Data Model: Frontend Web Application (Next.js 16+)

**Feature**: 003-nextjs-frontend | **Date**: 2026-02-17
**Purpose**: Document client-side data structures, API contracts, and state management for the Next.js frontend.

## Overview

The frontend does not maintain its own database but interacts with backend API endpoints to manage user authentication and task data. This document defines the TypeScript types and interfaces that represent entities on the client side.

## Entity Definitions

### User

Represents an authenticated user in the system. Managed by Better Auth and the backend authentication service.

**Client-Side Type**:
```typescript
interface User {
  id: string;              // UUID from backend
  email: string;           // User's email address
  createdAt: string;       // ISO 8601 timestamp
}
```

**Source**: Backend API (feature 001-authentication-layer)

**Validation Rules**:
- `id`: UUID format (validated by backend)
- `email`: Valid email format (validated by Better Auth and backend)
- `createdAt`: ISO 8601 datetime string

**State Management**:
- Stored in authentication context after successful sign-in
- Persisted across page reloads via Better Auth session
- Cleared on sign-out or session expiration

**Related Operations**:
- Sign-up: POST /auth/register → Creates user in backend
- Sign-in: POST /auth/sign-in → Returns user data and JWT token
- Get current user: Extracted from JWT token claims

---

### Task

Represents a to-do item belonging to a specific user.

**Client-Side Type**:
```typescript
interface Task {
  id: string;              // UUID from backend
  userId: string;          // UUID of task owner
  title: string;           // Task title (1-500 chars)
  description: string | null;  // Optional description (max 5000 chars)
  completed: boolean;      // Completion status
  createdAt: string;       // ISO 8601 timestamp
  updatedAt: string;       // ISO 8601 timestamp
}
```

**Source**: Backend API (feature 002-task-service)

**Validation Rules** (enforced client-side before API calls):
- `title`: Required, min 1 char, max 500 chars
- `description`: Optional, max 5000 chars
- `completed`: Boolean (true/false)
- `id`, `userId`: UUID format (read-only, set by backend)
- `createdAt`, `updatedAt`: ISO 8601 datetime strings (read-only, set by backend)

**State Management**:
- Fetched from backend on dashboard load
- Stored in component state (useState) or context
- Updated optimistically for mutations (create, edit, delete, toggle)
- Reverted on API error

**Related Operations**:
- List tasks: GET /api/tasks → Returns Task[]
- Create task: POST /api/tasks → Returns Task
- Get single task: GET /api/tasks/{id} → Returns Task
- Update task: PUT /api/tasks/{id} → Returns Task
- Toggle completion: PATCH /api/tasks/{id}/complete → Returns Task
- Delete task: DELETE /api/tasks/{id} → Returns success message

---

### Session

Represents an authenticated user session with JWT token.

**Client-Side Type**:
```typescript
interface Session {
  user: User;              // Current authenticated user
  token: string;           // JWT token
  expiresAt: string;       // ISO 8601 timestamp (24 hours from sign-in)
}
```

**Source**: Better Auth library

**Validation Rules**:
- `token`: JWT format (validated by Better Auth)
- `expiresAt`: ISO 8601 datetime string, 24 hours from creation
- `user`: Valid User object

**State Management**:
- Managed by Better Auth authentication context
- Stored in httpOnly cookies (secure, not accessible via JavaScript)
- Automatically refreshed before expiration (if Better Auth supports)
- Cleared on sign-out or expiration

**Related Operations**:
- Create session: Sign-in → Better Auth generates JWT
- Validate session: Middleware checks token validity
- Refresh session: Better Auth handles token refresh (if configured)
- Destroy session: Sign-out → Better Auth clears cookies

---

## API Request/Response Types

### Authentication

**Sign-Up Request**:
```typescript
interface SignUpRequest {
  email: string;           // Valid email format
  password: string;        // Min 8 characters (backend enforces)
}
```

**Sign-Up Response**:
```typescript
interface SignUpResponse {
  user: User;              // Created user
  token: string;           // JWT token
}
```

**Sign-In Request**:
```typescript
interface SignInRequest {
  email: string;           // Registered email
  password: string;        // User's password
}
```

**Sign-In Response**:
```typescript
interface SignInResponse {
  user: User;              // Authenticated user
  token: string;           // JWT token
}
```

---

### Task Management

**Create Task Request**:
```typescript
interface CreateTaskRequest {
  title: string;           // Required, 1-500 chars
  description?: string;    // Optional, max 5000 chars
}
```

**Create Task Response**:
```typescript
type CreateTaskResponse = Task;  // Newly created task with id, timestamps
```

**Update Task Request**:
```typescript
interface UpdateTaskRequest {
  title: string;           // Required, 1-500 chars
  description: string | null;  // Optional, max 5000 chars
  completed: boolean;      // Completion status
}
```

**Update Task Response**:
```typescript
type UpdateTaskResponse = Task;  // Updated task with new updatedAt
```

**Toggle Completion Request**:
```typescript
interface ToggleCompletionRequest {
  completed: boolean;      // New completion status
}
```

**Toggle Completion Response**:
```typescript
type ToggleCompletionResponse = Task;  // Updated task
```

**Delete Task Response**:
```typescript
interface DeleteTaskResponse {
  message: string;         // Success message
}
```

**List Tasks Response**:
```typescript
type ListTasksResponse = Task[];  // Array of tasks, ordered by createdAt desc
```

---

## Error Response Types

All API errors follow a consistent format:

```typescript
interface ApiError {
  error: string;           // Error message
  statusCode: number;      // HTTP status code
  details?: string;        // Optional additional details
}
```

**Common Error Codes**:
- `400`: Validation error (invalid input)
- `401`: Unauthorized (missing or expired token)
- `403`: Forbidden (access denied)
- `404`: Not found (task doesn't exist or not owned by user)
- `500`: Internal server error

---

## Validation Schemas (Zod)

Client-side validation schemas for forms:

```typescript
import { z } from 'zod';

// Task creation/editing
export const taskSchema = z.object({
  title: z.string()
    .min(1, 'Title is required')
    .max(500, 'Title must be 500 characters or less'),
  description: z.string()
    .max(5000, 'Description must be 5000 characters or less')
    .optional()
    .nullable(),
});

// Task completion toggle
export const completionSchema = z.object({
  completed: z.boolean(),
});

// Sign-up form
export const signUpSchema = z.object({
  email: z.string()
    .email('Invalid email address'),
  password: z.string()
    .min(8, 'Password must be at least 8 characters'),
});

// Sign-in form
export const signInSchema = z.object({
  email: z.string()
    .email('Invalid email address'),
  password: z.string()
    .min(1, 'Password is required'),
});
```

---

## State Management Architecture

### Authentication State (Context API)

```typescript
interface AuthContextValue {
  user: User | null;           // Current user or null if not authenticated
  session: Session | null;     // Current session or null
  isLoading: boolean;          // Loading state during auth operations
  error: string | null;        // Error message if auth fails
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
}
```

**Provider**: `AuthProvider` wraps the entire app in `app/layout.tsx`
**Consumer**: Any component can access via `useAuth()` hook

---

### Task State (Component-Local)

```typescript
interface TaskState {
  tasks: Task[];               // List of tasks
  isLoading: boolean;          // Loading state during fetch
  error: string | null;        // Error message if fetch fails
}
```

**Management**: Stored in dashboard component state
**Updates**: Optimistic updates for mutations, refetch on error

---

## Data Flow Diagrams

### Authentication Flow

```
User → Sign-In Form → Better Auth → Backend API → JWT Token
                                                      ↓
                                            Auth Context (Session)
                                                      ↓
                                            Protected Routes Accessible
```

### Task CRUD Flow

```
User → Dashboard → API Client (+ JWT) → Backend API → Database
                        ↓                      ↓
                  Optimistic Update      Success/Error
                        ↓                      ↓
                  UI Updates            Confirm/Revert
```

---

## Relationships

### User ↔ Task (One-to-Many)

- One user can have many tasks
- Each task belongs to exactly one user
- Relationship enforced by backend via `userId` foreign key
- Frontend filters tasks by authenticated user (backend enforces via JWT)

### User ↔ Session (One-to-One)

- One user can have one active session at a time (per device/browser)
- Session contains user information and JWT token
- Session managed by Better Auth

---

## Data Integrity Rules

### Client-Side Validation

1. **Task Title**: Must be 1-500 characters (enforced before API call)
2. **Task Description**: Must be ≤5000 characters if provided (enforced before API call)
3. **Email Format**: Must be valid email (enforced by Zod schema)
4. **Password Length**: Must be ≥8 characters (enforced by Zod schema)

### Backend Validation (Trusted)

1. **User Isolation**: Backend ensures tasks are filtered by `userId` from JWT
2. **UUID Format**: Backend validates all UUID fields
3. **Referential Integrity**: Backend enforces foreign key constraints
4. **Timestamps**: Backend sets `createdAt` and `updatedAt` automatically

---

## Performance Considerations

### Optimistic Updates

For better UX, mutations update the UI immediately before API confirmation:

1. **Create Task**: Add task to local state with temporary ID, replace with real ID on success
2. **Update Task**: Update task in local state, revert on error
3. **Delete Task**: Remove task from local state, restore on error
4. **Toggle Completion**: Update completed flag, revert on error

### Caching Strategy

- **Initial Load**: Fetch all tasks on dashboard mount
- **After Mutations**: Refetch task list to ensure consistency
- **Future Enhancement**: Consider React Query for automatic caching and refetching

---

## Security Considerations

### Token Handling

- JWT tokens stored in httpOnly cookies (not localStorage)
- Tokens automatically attached to API requests via API client
- Tokens validated by backend on every request
- Expired tokens trigger re-authentication flow

### Data Isolation

- Frontend never stores other users' data
- Backend enforces user isolation via JWT user_id claim
- All API requests include JWT token for user identification

### Input Sanitization

- Client-side validation prevents malformed data
- Backend performs additional validation and sanitization
- XSS protection via React's automatic escaping

---

## Migration Notes

This is a new frontend implementation. No data migration required.

**Initial State**:
- No existing frontend data
- Backend database (feature 002) already contains task schema
- Authentication layer (feature 001) already exists

**Integration Points**:
- Backend API base URL: Configured via `NEXT_PUBLIC_API_URL` environment variable
- Better Auth secret: Configured via `BETTER_AUTH_SECRET` (must match backend)

---

## Future Enhancements

Potential data model extensions (out of scope for current implementation):

1. **Task Categories/Tags**: Add `tags: string[]` field to Task
2. **Task Due Dates**: Add `dueDate: string | null` field to Task
3. **Task Priority**: Add `priority: 'low' | 'medium' | 'high'` field to Task
4. **Task Attachments**: Add `attachments: Attachment[]` relationship
5. **User Preferences**: Add `preferences: UserPreferences` to User
6. **Pagination**: Add pagination metadata to ListTasksResponse for large datasets
