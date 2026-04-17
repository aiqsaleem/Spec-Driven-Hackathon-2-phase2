---
id: 002
title: OpenAI Agents SDK MCP Integration Research
stage: research
date: 2026-02-27
surface: agent
model: claude-sonnet-4-6
feature: 004-mcp-chatbot
branch: 004-mcp-chatbot
user: Muhammad Faiq
command: research
labels: ["openai-agents", "mcp", "fastapi", "integration-patterns", "tool-calling"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - E:\Spec-Driven-Development\Hackathon2\phase2\research-openai-agents-mcp-integration.md
tests:
  - None (research task)
---

## Prompt

Research OpenAI Agents SDK integration patterns for a FastAPI backend that needs to:
1. Configure an agent with MCP tool access
2. Execute the agent with conversation history
3. Extract tool calls from agent responses
4. Handle tool execution errors gracefully
5. Return structured responses with tool call logs

Focus on:
- Agent initialization and configuration
- Tool registration patterns
- Conversation history format
- Error handling best practices
- Response structure for tool calls

Provide concrete code patterns and configuration examples.

## Response snapshot

Conducted comprehensive research on OpenAI Agents SDK and MCP integration patterns. Key findings:

**Package Ecosystem:**
- `openai-agents` (v0.10.2) - Production-ready agent orchestration framework that replaced Swarm
- `mcp` (v1.26.0) - Model Context Protocol for standardized tool integration
- `anthropic` - Alternative approach using Claude API with MCP tools

**Agent Configuration Patterns:**
1. Basic agent setup with `@function_tool` decorator for tool definitions
2. MCP server integration via `mcp_servers` parameter in Agent class
3. Session management using SQLiteSession or RedisSession for conversation persistence

**Execution Patterns:**
- Synchronous: `Runner.run_sync()` for non-async contexts
- Asynchronous: `Runner.run()` with session management
- Streaming: `Runner.run_streamed()` for real-time event tracking

**Tool Call Extraction:**
- Access via `result.new_items` containing tool_use and tool_result items
- Structured logging with tool_name, arguments, results, and errors
- Support for streaming tool call events

**Error Handling:**
- MaxTurnsExceeded exception for infinite loop prevention
- GuardrailTripwireTriggered for safety violations
- Tool-level error handling: return error strings (sent to LLM) or raise exceptions (fail run)
- Custom error handlers via RunConfig

**Response Structures:**
- RunResult with final_output, new_items, raw_responses
- Pydantic models for structured API responses
- Tool call logs with timestamps, arguments, results, and error tracking

**Alternative Approach:**
- Direct MCP client integration with Anthropic Claude API
- Manual conversation management with tool_result messages
- More control but requires more boilerplate

Created comprehensive documentation with 8 sections covering all integration patterns, complete code examples, FastAPI endpoint implementations, and dependency requirements.

## Outcome

- ✅ Impact: Comprehensive research document created with concrete integration patterns for FastAPI backend with OpenAI Agents SDK and MCP tools
- 🧪 Tests: None (research documentation task)
- 📁 Files: Created research-openai-agents-mcp-integration.md with 8 detailed sections and code examples
- 🔁 Next prompts: Implement agent endpoint in FastAPI backend using researched patterns
- 🧠 Reflection: Research successfully identified two viable approaches (OpenAI Agents SDK vs direct MCP+Anthropic), with clear tradeoffs documented. The OpenAI Agents SDK approach is recommended for production due to built-in session management and automatic tool execution loops.

## Evaluation notes (flywheel)

- Failure modes observed: Initial web searches failed due to API errors, required fallback to WebFetch for documentation access. Some GitHub raw file URLs returned 404, required navigation through repository structure.
- Graders run and results (PASS/FAIL): N/A (research task)
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Implement a minimal FastAPI endpoint using the OpenAI Agents SDK pattern with one MCP tool to validate the integration approach
