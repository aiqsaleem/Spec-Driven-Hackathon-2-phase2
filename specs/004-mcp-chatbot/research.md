# Research: AI Chatbot with MCP Agent Architecture

**Feature**: 004-mcp-chatbot
**Date**: 2026-02-27
**Purpose**: Research integration patterns for OpenAI Agents SDK, MCP tools, stateless conversation management, and frontend chat interface

## 1. OpenAI Agents SDK Integration

### Key Findings

**Recommended Approach**: OpenAI Agents SDK with built-in session management
- Package: `openai-agents` v0.10.2+
- Built-in SQLite/Redis session support
- Automatic tool execution loop
- Structured outputs with Pydantic
- Handles conversation history automatically

### Agent Configuration Pattern

```python
from openai_agents import Agent, Runner
from openai_agents.session import SQLiteSession

agent = Agent(
    name="TaskAssistant",
    instructions="You are a helpful task management assistant...",
    tools=[function_tool1, function_tool2],
    mcp_servers=[mcp_session],
    model="gpt-4.1"
)

# Execute with conversation history
result = await Runner.run(
    agent,
    input=user_input,
    session=SQLiteSession(db_path, session_id),
    max_turns=10
)
```

### Tool Call Extraction

- Access via `result.new_items` containing tool_use and tool_result types
- Structured logging with timestamps, arguments, results, errors
- Support for streaming with real-time events

### Error Handling

- `MaxTurnsExceeded` - prevents infinite loops
- `GuardrailTripwireTriggered` - safety violations
- Tool-level: return error strings (sent to LLM) or raise exceptions (fail run)
- Custom error handlers via `RunConfig`

**Decision**: Use OpenAI Agents SDK for production-ready agent orchestration with automatic conversation management and tool execution.

**Rationale**: Built-in session management, structured outputs, and comprehensive error handling reduce implementation complexity while maintaining flexibility.

## 2. Stateless Conversation Management

### Database Schema Design

**Core Tables**:

1. **Conversations**: User-scoped chat sessions
   - `id` (UUID, PK)
   - `user_id` (UUID, FK to users)
   - `title` (VARCHAR 255)
   - `model` (VARCHAR 100)
   - `system_prompt` (TEXT)
   - `metadata` (JSONB)
   - `created_at`, `updated_at`, `archived_at` (TIMESTAMP)

2. **Messages**: Individual messages in conversations
   - `id` (UUID, PK)
   - `conversation_id` (UUID, FK to conversations)
   - `role` (VARCHAR 20: user/assistant/system)
   - `content` (TEXT)
   - `token_count` (INTEGER)
   - `sequence_number` (INTEGER, unique per conversation)
   - `has_tool_calls` (BOOLEAN)
   - `metadata` (JSONB)
   - `created_at` (TIMESTAMP)

3. **Tool Calls**: Logged tool invocations
   - `id` (UUID, PK)
   - `message_id` (UUID, FK to messages)
   - `tool_name` (VARCHAR 100)
   - `tool_input` (JSONB)
   - `tool_output` (JSONB)
   - `status` (VARCHAR 20: pending/running/completed/failed)
   - `execution_time_ms` (INTEGER)
   - `error_message` (TEXT)
   - `call_sequence` (INTEGER)
   - `created_at`, `completed_at` (TIMESTAMP)

### Context Window Management Strategies

**Strategy 1: Fixed Window (Last N Messages)**
- Simple, predictable
- May cut off important context
- Recommended: 20-50 messages

**Strategy 2: Token-Based Window**
- Maximizes context usage
- Variable message count
- Recommended: 100,000 token budget with 4,000 reserved for response

**Strategy 3: Hybrid with Summarization**
- Keep recent messages + summary of older messages
- Maintains both detail and historical context
- Requires summarization step

**Decision**: Use Token-Based Window (Strategy 2) with 50-message fallback limit.

**Rationale**: Maximizes context usage while preventing excessive token costs. Simple to implement without requiring summarization infrastructure.

### Stateless Request Handling

**Pattern**:
1. Validate JWT and extract user_id
2. Fetch conversation history from database
3. Store user message
4. Reconstruct context for agent
5. Execute agent with MCP tools
6. Store assistant response and tool calls
7. Return structured response

**Key Principle**: Every request reconstructs full context from database. No server-side memory between requests.

## 3. MCP SDK Implementation

### Server Initialization

**Framework**: FastMCP (official Python MCP SDK)
- Automatic tool registration via decorators
- Built-in JWT token claim extraction
- Dependency injection for database sessions
- Lifespan management for connection pools

```python
from fastmcp import FastMCP
from contextlib import asynccontextmanager

@asynccontextmanager
async def db_lifespan(server):
    engine = create_engine(DATABASE_URL)
    try:
        yield {"db_engine": engine}
    finally:
        engine.dispose()

mcp = FastMCP("TaskManagementServer")
mcp.lifespan(db_lifespan)
```

### Tool Definition Pattern

```python
from fastmcp import FastMCP
from fastmcp.dependencies import TokenClaim, Depends
from uuid import UUID

@mcp.tool
async def create_task(
    title: str,
    description: str | None = None,
    user_id: UUID = TokenClaim("sub"),  # Injected from JWT, NOT visible to LLM
    db: Session = Depends(get_db)
) -> dict:
    """Create a new task for the authenticated user."""
    # user_id automatically enforces user isolation
    # Only title and description are exposed as tool parameters
    pass
```

### User Isolation Pattern

**Critical**: Use `TokenClaim("sub")` to inject user_id from JWT token
- NOT visible to LLM as a tool parameter
- Automatically enforces user-scoped operations
- Prevents cross-user data access

### Tool Response Format

**Success**:
```python
return {
    "id": str(task.id),
    "title": task.title,
    "completed": task.completed
}
```

**Error**:
```python
return {
    "error": "Task not found",
    "isError": True
}
```

**Decision**: Use FastMCP with TokenClaim dependency injection for automatic user isolation.

**Rationale**: Eliminates manual user_id validation in every tool. Declarative approach reduces security vulnerabilities.

## 4. Frontend Chat Interface Integration

### Component Architecture

**Core Components**:
- `ChatInterface`: Main container with state management
- `MessageList`: Scrollable message display with auto-scroll
- `ChatMessage`: Individual message rendering (user/assistant/system)
- `ChatInput`: Text input with submit/cancel controls
- `ToolCallDisplay`: Expandable tool call visualization

### API Client Pattern

```typescript
class ChatApiClient {
  private getToken: () => string | null;

  async sendMessage(data: {
    conversation_id?: string;
    message: string;
  }) {
    const token = this.getToken();
    return fetch('/api/chat/messages', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(data)
    });
  }
}
```

### State Management

**Hook-based approach**:
- `useChat`: Message state, send/cancel operations
- `useConversationPersistence`: Conversation list management
- Optimistic updates for user messages
- Error rollback on failure

### JWT Token Handling

**Pattern**:
1. Store token in localStorage on authentication
2. Attach to all API requests via Authorization header
3. Handle 401 responses by redirecting to login
4. Token refresh handled by existing Better Auth integration

**Decision**: Use custom chat interface components with hook-based state management.

**Rationale**: OpenAI ChatKit is not a real product (research agent provided generic patterns). Custom implementation provides full control over UI/UX and integrates seamlessly with existing Next.js architecture.

## 5. Integration Architecture

### Request Flow

```
User Input (ChatKit UI)
    ↓
POST /api/{user_id}/chat (FastAPI)
    ↓
JWT Validation (Better Auth)
    ↓
Fetch Conversation History (PostgreSQL)
    ↓
Store User Message (PostgreSQL)
    ↓
OpenAI Agent Execution (Agents SDK)
    ↓
MCP Tool Invocation (FastMCP)
    ↓
Database Operations (SQLModel)
    ↓
Store Assistant Response + Tool Calls (PostgreSQL)
    ↓
Return Structured Response (JSON)
    ↓
Render in UI (React Components)
```

### Stateless Guarantee

**Verification Points**:
1. No global variables for conversation state
2. No in-memory caching of messages
3. Database query on every request
4. Agent session reconstructed from DB
5. Server restart = no data loss

## 6. Technology Stack Decisions

| Component | Technology | Version | Rationale |
|-----------|-----------|---------|-----------|
| Agent Framework | OpenAI Agents SDK | 0.10.2+ | Built-in session management, tool execution |
| MCP Server | FastMCP | 1.26.0+ | Official Python SDK, dependency injection |
| Database ORM | SQLModel | Latest | Type-safe, existing project standard |
| Database | Neon PostgreSQL | Serverless | Existing infrastructure, JSONB support |
| Frontend Framework | Next.js | 16+ | Existing project standard |
| Auth | Better Auth (JWT) | Latest | Existing implementation |
| Chat UI | Custom React Components | N/A | Full control, no ChatKit dependency |

## 7. Performance Considerations

### Database Optimization

**Indexes**:
- `conversations(user_id, updated_at DESC)` - conversation list
- `messages(conversation_id, sequence_number)` - history retrieval
- `tool_calls(message_id, call_sequence)` - tool call reconstruction

**Query Patterns**:
- Use `LIMIT` for context window management
- Lateral joins for conversation list with last message
- Atomic sequence numbering with `SELECT FOR UPDATE`

### Caching Strategy

**Optional Redis Layer**:
- Cache conversation history (1-hour TTL)
- Invalidate on new messages
- Reduces database load for active conversations

**Decision**: Implement without caching initially. Add Redis if performance testing reveals bottlenecks.

## 8. Security Considerations

### JWT Validation

- Validate on every request (no session state)
- Extract user_id from "sub" claim
- Match route parameter to token claim
- Return 401 on invalid/expired tokens

### User Isolation

- All database queries filtered by user_id
- MCP tools use TokenClaim injection
- Foreign key constraints enforce referential integrity
- No cross-user conversation access

### Tool Security

- Input validation via Pydantic schemas
- Output sanitization for error messages
- No exposure of internal system details
- Rate limiting on tool execution (future enhancement)

## 9. Testing Strategy

### Unit Tests

- MCP tool functions (mocked database)
- Conversation history reconstruction
- Token claim extraction
- Error handling paths

### Integration Tests

- Full request cycle: UI → API → Agent → MCP → DB
- JWT authentication flow
- Conversation persistence across requests
- Tool execution with database operations

### Stateless Verification

- Server restart test: conversation resumes correctly
- Concurrent request test: no race conditions
- Multi-user test: complete data isolation

## 10. Open Questions & Decisions

### Resolved

✅ **Agent Framework**: OpenAI Agents SDK (built-in features reduce complexity)
✅ **MCP Implementation**: FastMCP with TokenClaim injection
✅ **Context Window**: Token-based with 50-message fallback
✅ **Frontend**: Custom React components (no ChatKit dependency)
✅ **Database Schema**: Conversations + Messages + Tool Calls tables

### Deferred

⏸️ **Caching**: Implement if performance testing shows need
⏸️ **Streaming**: Not required for MVP, can add later
⏸️ **Conversation Summarization**: Not needed with token-based window

## Summary

This research establishes a clear technical foundation for implementing a stateless AI chatbot with MCP agent architecture. Key decisions prioritize:

1. **Simplicity**: Use built-in features (OpenAI Agents SDK session management)
2. **Security**: Automatic user isolation via TokenClaim injection
3. **Statelessness**: Database-backed conversation reconstruction
4. **Maintainability**: Type-safe schemas, declarative tool definitions
5. **Scalability**: Horizontal scaling ready, optional caching layer

All technologies align with project constitution requirements and existing infrastructure.
