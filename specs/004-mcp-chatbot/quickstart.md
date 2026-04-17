# Quickstart: AI Chatbot with MCP Agent Architecture

**Feature**: 004-mcp-chatbot
**Date**: 2026-02-27
**Purpose**: Quick reference guide for implementing and testing the AI chatbot feature

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL (Neon Serverless)
- OpenAI API key
- Better Auth configured with JWT

## Environment Setup

### Backend Environment Variables

```bash
# backend/.env
DATABASE_URL=postgresql://user:password@host/database
OPENAI_API_KEY=sk-...
BETTER_AUTH_SECRET=your-shared-secret
JWT_SECRET=your-jwt-secret
MCP_SERVER_PORT=8001
API_PORT=8002
```

### Frontend Environment Variables

```bash
# frontend/.env.local
NEXT_PUBLIC_API_URL=http://localhost:8002
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:8002/api/auth
```

## Installation

### Backend Dependencies

```bash
cd backend
pip install -r requirements.txt

# New dependencies for this feature:
pip install openai-agents>=0.10.2
pip install fastmcp>=1.26.0
pip install openai>=1.0.0
```

### Frontend Dependencies

```bash
cd frontend
npm install

# No new dependencies required (uses existing Next.js setup)
```

## Database Migration

```bash
cd backend
alembic upgrade head  # Applies migration 006 (conversations, messages, tool_calls)
```

## Implementation Checklist

### Phase 1: Database Models ✓

- [x] Create Conversation model (`backend/src/models/conversation.py`)
- [x] Create Message model (`backend/src/models/message.py`)
- [x] Run Alembic migration 006
- [x] Verify tables created in database

### Phase 2: MCP Server

- [ ] Create MCP server initialization (`backend/src/mcp/server.py`)
- [ ] Implement create_task tool (`backend/src/mcp/tools/create_task.py`)
- [ ] Implement list_tasks tool (`backend/src/mcp/tools/list_tasks.py`)
- [ ] Implement update_task tool (`backend/src/mcp/tools/update_task.py`)
- [ ] Implement complete_task tool (`backend/src/mcp/tools/complete_task.py`)
- [ ] Implement delete_task tool (`backend/src/mcp/tools/delete_task.py`)
- [ ] Test MCP server standalone

### Phase 3: Agent Configuration

- [ ] Create agent config (`backend/src/agent/config.py`)
- [ ] Implement agent orchestrator (`backend/src/agent/orchestrator.py`)
- [ ] Configure OpenAI Agents SDK with MCP tools
- [ ] Test agent execution with mock tools

### Phase 4: Chat API Endpoint

- [ ] Implement POST /api/{user_id}/chat (`backend/src/api/chat.py`)
- [ ] Add JWT validation middleware
- [ ] Implement conversation history reconstruction
- [ ] Implement message persistence
- [ ] Implement tool call logging
- [ ] Test endpoint with curl/Postman

### Phase 5: Frontend Integration

- [ ] Create chat page (`frontend/src/app/(protected)/chat/page.tsx`)
- [ ] Implement ChatInterface component (`frontend/src/components/chat/ChatInterface.tsx`)
- [ ] Implement MessageList component (`frontend/src/components/chat/MessageList.tsx`)
- [ ] Implement ChatInput component (`frontend/src/components/chat/ChatInput.tsx`)
- [ ] Create chat API client (`frontend/src/services/chatApi.ts`)
- [ ] Test UI with backend

### Phase 6: Testing & Validation

- [ ] Test natural language task creation
- [ ] Test task listing and status updates
- [ ] Test conversation persistence across server restarts
- [ ] Test user isolation (multi-user scenario)
- [ ] Test error handling (invalid task IDs, unauthorized access)
- [ ] Verify tool calls logged correctly

## Quick Test Commands

### Test Database Connection

```bash
cd backend
python -c "from src.core.database import engine; print(engine.connect())"
```

### Test MCP Server

```bash
cd backend
python -m src.mcp.server
# Server should start on port 8001
```

### Test Chat Endpoint

```bash
# Get JWT token first
TOKEN=$(curl -X POST http://localhost:8002/api/auth/sign-in \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password"}' \
  | jq -r '.token')

# Send chat message
curl -X POST http://localhost:8002/api/{user_id}/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Add a task to buy groceries"
  }'
```

### Test Frontend

```bash
cd frontend
npm run dev
# Navigate to http://localhost:3000/chat
```

## Verification Steps

### 1. Stateless Server Verification

```bash
# Start backend
cd backend && uvicorn src.main:app --reload

# Send a message
curl -X POST http://localhost:8002/api/{user_id}/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add task: test stateless"}'

# Restart backend (Ctrl+C, then restart)
uvicorn src.main:app --reload

# Send another message in same conversation
curl -X POST http://localhost:8002/api/{user_id}/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "<conversation_id_from_first_response>",
    "message": "What tasks do I have?"
  }'

# Should return the task created before restart
```

### 2. User Isolation Verification

```bash
# Create two users and get their tokens
TOKEN_USER1=$(curl -X POST http://localhost:8002/api/auth/sign-in \
  -H "Content-Type: application/json" \
  -d '{"email":"user1@example.com","password":"password"}' \
  | jq -r '.token')

TOKEN_USER2=$(curl -X POST http://localhost:8002/api/auth/sign-in \
  -H "Content-Type: application/json" \
  -d '{"email":"user2@example.com","password":"password"}' \
  | jq -r '.token')

# User 1 creates a task
curl -X POST http://localhost:8002/api/user1_id/chat \
  -H "Authorization: Bearer $TOKEN_USER1" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add task: user1 task"}'

# User 2 lists tasks (should not see user1's task)
curl -X POST http://localhost:8002/api/user2_id/chat \
  -H "Authorization: Bearer $TOKEN_USER2" \
  -H "Content-Type: application/json" \
  -d '{"message": "List my tasks"}'
```

### 3. Tool Call Logging Verification

```bash
# Send message that triggers tool
curl -X POST http://localhost:8002/api/{user_id}/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Add task: verify tool logging"}' \
  | jq '.tool_calls'

# Should return array with tool call details:
# - tool_name: "create_task"
# - tool_input: {"title": "verify tool logging"}
# - tool_output: {"id": "...", "title": "...", "completed": false}
# - status: "completed"
# - execution_time_ms: <number>
```

## Common Issues & Solutions

### Issue: "No module named 'openai_agents'"

**Solution**: Install OpenAI Agents SDK
```bash
pip install openai-agents>=0.10.2
```

### Issue: "MCP server connection refused"

**Solution**: Ensure MCP server is running on correct port
```bash
# Check MCP_SERVER_PORT in .env
# Start MCP server: python -m src.mcp.server
```

### Issue: "JWT token invalid"

**Solution**: Verify BETTER_AUTH_SECRET matches between frontend and backend
```bash
# Check both .env files have identical BETTER_AUTH_SECRET
```

### Issue: "Conversation not found after server restart"

**Solution**: Verify database connection and migration applied
```bash
alembic current  # Should show revision 006
psql $DATABASE_URL -c "SELECT COUNT(*) FROM conversations;"
```

### Issue: "Tool calls not appearing in response"

**Solution**: Check agent configuration includes MCP tools
```python
# In backend/src/agent/config.py
agent = Agent(
    name="TaskAssistant",
    tools=[...],  # Ensure MCP tools are registered
    mcp_servers=[mcp_session]  # Ensure MCP server connected
)
```

## Performance Benchmarks

### Expected Response Times

- Chat endpoint (no tools): < 1 second
- Chat endpoint (with tool execution): < 3 seconds
- Conversation history load (50 messages): < 500ms
- Database query (conversation list): < 200ms

### Token Usage Estimates

- Average user message: ~50 tokens
- Average assistant response: ~100 tokens
- System prompt: ~200 tokens
- Context window (50 messages): ~7,500 tokens
- Total per request: ~8,000 tokens

## Development Workflow

1. **Start Backend**:
   ```bash
   cd backend
   uvicorn src.main:app --reload --port 8002
   ```

2. **Start MCP Server** (if separate process):
   ```bash
   cd backend
   python -m src.mcp.server
   ```

3. **Start Frontend**:
   ```bash
   cd frontend
   npm run dev
   ```

4. **Test Flow**:
   - Sign in at http://localhost:3000/sign-in
   - Navigate to http://localhost:3000/chat
   - Send message: "Add a task to test the chatbot"
   - Verify task created in database
   - Send message: "What tasks do I have?"
   - Verify task listed in response

## Debugging Tips

### Enable Verbose Logging

```python
# backend/src/main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Inspect Database State

```sql
-- Check conversations
SELECT id, user_id, title, created_at FROM conversations ORDER BY created_at DESC LIMIT 10;

-- Check messages
SELECT id, conversation_id, role, LEFT(content, 50) as content_preview, sequence_number
FROM messages
WHERE conversation_id = '<conversation_id>'
ORDER BY sequence_number;

-- Check tool calls
SELECT id, message_id, tool_name, status, execution_time_ms
FROM tool_calls
WHERE message_id = '<message_id>';
```

### Monitor Agent Execution

```python
# Add logging in agent orchestrator
import logging
logger = logging.getLogger(__name__)

async def execute_agent(user_input: str, history: List[dict]):
    logger.info(f"Executing agent with input: {user_input}")
    logger.info(f"History length: {len(history)} messages")

    result = await Runner.run(agent, input=user_input, session=session)

    logger.info(f"Agent result: {result.new_items}")
    return result
```

## Next Steps

After completing implementation:

1. Run full test suite
2. Perform load testing (concurrent users)
3. Verify stateless guarantee (server restarts)
4. Test error scenarios (network failures, API timeouts)
5. Document any deviations from plan
6. Create demo video for hackathon judges

## Resources

- [OpenAI Agents SDK Documentation](https://github.com/openai/openai-agents-python)
- [FastMCP Documentation](https://github.com/jlowin/fastmcp)
- [SQLModel Documentation](https://sqlmodel.tiangolo.com/)
- [Better Auth Documentation](https://www.better-auth.com/)
- [Feature Specification](./spec.md)
- [Implementation Plan](./plan.md)
- [Data Model](./data-model.md)
