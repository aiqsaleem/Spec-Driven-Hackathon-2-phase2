---
id: 002
title: AI Chatbot MCP Architecture Constitution
stage: constitution
date: 2026-02-27
surface: agent
model: claude-sonnet-4-6
feature: none
branch: main
user: Muhammad Faiq
command: /sp.constitution
labels: ["constitution", "mcp-architecture", "ai-chatbot", "major-version"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - none
---

## Prompt

```text
/sp.constitution

Project: Spec-4 — AI Chatbot with MCP Agent Architecture (Phase-III)

Core principles:
- Agent-driven task management via MCP tools
- Stateless server design (no in-memory session state)
- Strict user isolation via JWT authentication
- Tool-only data mutation (no direct DB writes from agent)
- Spec-first, no manual coding

Key standards:
- All task operations exposed as MCP tools
- Chat endpoint reconstructs conversation from database each request
- JWT required on all endpoints
- user_id must match verified token identity
- Conversations and messages persisted in Neon PostgreSQL
- Tool calls logged and returned in API response
- Clear separation: Chat API → Agent → MCP Tools → DB

Constraints:
- Frontend: OpenAI ChatKit
- Backend: FastAPI
- AI: OpenAI Agents SDK
- MCP: Official MCP SDK
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- Auth: Better Auth (JWT)
- No server-side memory
- No manual coding

Success criteria:
- Users manage tasks via natural language
- Agent correctly invokes add/list/update/delete/complete tools
- Conversations persist across requests and restarts
- All operations are user-scoped and secure
- Errors handled gracefully
- Fully implemented via spec → plan → tasks workflow
```

## Response snapshot

Updated project constitution from v1.0.0 to v2.0.0 (MAJOR version bump) to reflect the shift from Todo Full-Stack Web Application to AI Chatbot with MCP Agent Architecture.

**Key Changes:**
- Redefined 6 existing principles to align with MCP agent architecture
- Added 4 new principles: Agent-Driven Task Management, Stateless Server Design, Tool-Only Data Mutation, Conversation Persistence
- Updated technology stack: replaced Next.js with OpenAI ChatKit, added OpenAI Agents SDK and MCP SDK
- Enhanced quality standards for MCP tool exposure, conversation persistence, and natural language interaction
- Maintained compatibility with existing templates (spec, plan, tasks) and workflows (PHR, ADR)

**Sync Impact Report:**
- All templates verified as compatible
- No breaking changes to workflow commands
- Follow-up: Review existing features for compatibility with new architecture

## Outcome

- ✅ Impact: Constitution updated to v2.0.0 with 10 principles aligned to MCP agent architecture
- 🧪 Tests: N/A (documentation update)
- 📁 Files: Updated .specify/memory/constitution.md
- 🔁 Next prompts: Begin feature specification with /sp.specify for first MCP-based feature
- 🧠 Reflection: Major version bump appropriate due to complete architectural shift. All principles now enforce agent-driven, tool-based, stateless design.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Apply new constitution principles to first feature specification
