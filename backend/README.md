# Todo App Backend

Authentication and task management API built with FastAPI.

## Features

- User registration and authentication
- JWT-based stateless authentication
- Protected task management endpoints
- User data isolation
- PostgreSQL database with SQLModel ORM

## Prerequisites

- Python 3.11+
- PostgreSQL database (Neon Serverless PostgreSQL recommended)

## Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables**:

   Copy `.env.example` to `.env` and update values:
   ```bash
   cp .env.example .env
   ```

   Required variables:
   - `BETTER_AUTH_SECRET`: Shared secret for JWT verification (must match frontend)
   - `DATABASE_URL`: PostgreSQL connection string

3. **Run database migrations**:
   ```bash
   alembic upgrade head
   ```

4. **Start the server**:
   ```bash
   python -m uvicorn src.main:app --reload
   ```

   API will be available at `http://localhost:8000`

## API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Task Endpoints

All task endpoints require authentication via JWT token in the `Authorization: Bearer <token>` header.

**List Tasks**
- `GET /api/tasks` - Retrieve all tasks for authenticated user
- Returns: Array of tasks ordered by creation date (newest first)

**Create Task**
- `POST /api/tasks` - Create a new task
- Body: `{"title": "string", "description": "string (optional)"}`
- Returns: Created task with ID and timestamps

**Get Single Task**
- `GET /api/tasks/{task_id}` - Retrieve a specific task
- Returns: Task details if owned by authenticated user
- Errors: 404 if not found, 403 if not owned by user

**Update Task**
- `PUT /api/tasks/{task_id}` - Update task details
- Body: `{"title": "string", "description": "string", "completed": boolean}`
- Returns: Updated task with new timestamp

**Toggle Completion**
- `PATCH /api/tasks/{task_id}/complete` - Toggle task completion status
- Body: `{"completed": boolean}`
- Returns: Updated task

**Delete Task**
- `DELETE /api/tasks/{task_id}` - Permanently delete a task
- Returns: Success message

## Project Structure

```
backend/
├── src/
│   ├── models/          # SQLModel database models
│   ├── auth/            # JWT and authentication logic
│   ├── api/             # API endpoints and schemas
│   └── core/            # Configuration and utilities
├── alembic/             # Database migrations
└── tests/               # Test files
```

## Authentication Flow

1. User registers via POST `/auth/register`
2. User signs in via POST `/auth/sign-in` and receives JWT token
3. Client includes token in `Authorization: Bearer <token>` header
4. Backend verifies token and extracts user identity
5. All task operations are scoped to authenticated user

## Security

- Passwords hashed with bcrypt (12 rounds)
- JWT tokens expire after 24 hours
- User data isolation enforced at database query level
- All protected endpoints require valid JWT token

## Development

Run with auto-reload:
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```
