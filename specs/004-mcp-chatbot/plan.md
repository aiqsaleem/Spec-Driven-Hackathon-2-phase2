# Implementation Plan: AI Chatbot with MCP Agent Architecture

**Branch**: `004-mcp-chatbot` | **Date**: 2026-02-27 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/004-mcp-chatbot/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implement a stateless AI-powered chatbot that enables users to manage todo tasks through natural language conversation. The system integrates OpenAI ChatKit (frontend), FastAPI (backend), OpenAI Agents SDK (AI orchestration), and MCP tools (task operations) with all state persisted in Neon PostgreSQL and secured via JWT authentication. The architecture follows a layered approach: ChatKit UI → FastAPI Chat Endpoint → OpenAI Agent → MCP Server → Database, ensuring complete statelessness and horizontal scalability.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: FastAPI, OpenAI Agents SDK, Official MCP SDK, SQLModel, OpenAI ChatKit (frontend)
**Storage**: Neon Serverless PostgreSQL
**Testing**: pytest (backend), Jest/Vitest (frontend)
**Target Platform**: Linux server (backend), Web browser (frontend)
**Project Type**: Web application (frontend + backend)
**Performance Goals**: Chat response within 3 seconds (excluding OpenAI API latency), conversation history load within 2 seconds for 100 messages
**Constraints**: Stateless server (no in-memory session state), JWT authentication on all requests, all mutations through MCP tools only, conversation context limited to last 50 messages
**Scale/Scope**: Multi-user system with user isolation, support for concurrent chat requests, horizontal scalability readiness

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle Compliance

✅ **I. Spec-First Development**: Following `/sp.specify` → `/sp.plan` → `/sp.tasks` → `/sp.implement` workflow

✅ **II. Agent-Driven Task Management**: All task operations (create, list, update, complete, delete) exposed as MCP tools

✅ **III. Stateless Server Design**: No in-memory session state; conversation reconstructed from database on each request

✅ **IV. Strict User Isolation via JWT**: JWT validation on all endpoints; user_id matching enforced

✅ **V. Tool-Only Data Mutation**: Agent uses MCP tools exclusively; no direct database writes from agent code

✅ **VI. Conversation Persistence**: All conversations and messages persisted in PostgreSQL; tool calls logged

✅ **VII. Clean Architecture**: Clear separation: ChatKit → Chat API → Agent → MCP Tools → Database

✅ **VIII. Type-Safe Schemas**: SQLModel for database models; MCP tool schemas with validation

✅ **IX. Automation-First Workflow**: All code generated through spec-driven workflow; no manual coding

✅ **X. Traceability**: Feature maps to spec.md requirements; tool calls logged for audit

### Technology Stack Compliance

✅ **Frontend**: OpenAI ChatKit (as required)
✅ **Backend**: Python FastAPI (as required)
✅ **AI Agent**: OpenAI Agents SDK (as required)
✅ **MCP**: Official MCP SDK (as required)
✅ **ORM**: SQLModel (as required)
✅ **Database**: Neon Serverless PostgreSQL (as required)
✅ **Authentication**: Better Auth with JWT (as required)

### Quality Standards Compliance

✅ **API Design**: RESTful chat endpoint with structured response (conversation_id, response, tool_calls)
✅ **Data Integrity**: User isolation by user_id; foreign key constraints; no in-memory storage
✅ **User Experience**: Natural language interaction; loading states; graceful error handling

**Gate Status**: ✅ PASSED - All constitutional requirements satisfied

## Project Structure

### Documentation (this feature)

```text
specs/004-mcp-chatbot/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
│   ├── chat-api.openapi.yaml
│   └── mcp-tools.json
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── conversation.py      # Conversation model
│   │   ├── message.py           # Message model
│   │   └── task.py              # Existing Task model (reused)
│   ├── api/
│   │   └── chat.py              # POST /api/{user_id}/chat endpoint
│   ├── agent/
│   │   ├── config.py            # OpenAI Agents SDK configuration
│   │   └── orchestrator.py     # Agent execution logic
│   ├── mcp/
│   │   ├── server.py            # MCP server initialization
│   │   └── tools/
│   │       ├── add_task.py
│   │       ├── list_tasks.py
│   │       ├── update_task.py
│   │       ├── complete_task.py
│   │       └── delete_task.py
│   └── core/
│       ├── database.py          # Existing database connection
│       └── security.py          # Existing JWT validation
└── alembic/
    └── versions/
        └── 006_add_conversation_message_tables.py

frontend/
├── src/
│   ├── app/
│   │   └── (protected)/
│   │       └── chat/
│   │           └── page.tsx     # Chat page with ChatKit integration
│   ├── components/
│   │   └── chat/
│   │       ├── ChatInterface.tsx    # ChatKit wrapper
│   │       └── MessageList.tsx      # Message rendering
│   └── services/
│       └── chatApi.ts           # Chat API client with JWT
└── tests/
```

**Structure Decision**: Web application structure (Option 2) selected. Backend contains MCP server, agent orchestration, and chat API. Frontend integrates ChatKit component. Existing authentication and database infrastructure reused. New additions: conversation/message models, MCP tools, agent configuration, and chat endpoint.

## Complexity Tracking

> **No violations detected** - All constitutional requirements satisfied

This feature fully complies with all constitutional principles:
- Stateless server design (Principle III)
- Agent-driven task management via MCP tools (Principle II)
- Tool-only data mutation (Principle V)
- Strict user isolation via JWT (Principle IV)
- Conversation persistence in database (Principle VI)
- Clean architecture separation (Principle VII)
- Type-safe schemas with SQLModel (Principle VIII)

No complexity violations require justification.
