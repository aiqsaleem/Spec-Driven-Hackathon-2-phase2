# OpenAI Agents SDK + MCP Integration Patterns for FastAPI

## Overview

This document provides concrete integration patterns for building a FastAPI backend that uses the OpenAI Agents SDK with MCP (Model Context Protocol) tool access.

**Key Packages:**
- `openai-agents` (v0.10.2) - Agent orchestration framework
- `mcp` (v1.26.0) - Model Context Protocol client
- `anthropic` - For Claude API integration (alternative to OpenAI)

---

## 1. Agent Initialization and Configuration

### Basic Agent Setup

```python
from agents import Agent, function_tool, Runner
from typing import List

# Define tools using decorator
@function_tool
def get_weather(city: str) -> str:
    """Get current weather for a city."""
    return f"The weather in {city} is sunny."

@function_tool
def search_database(query: str) -> dict:
    """Search the database for information."""
    return {"results": [], "count": 0}

# Initialize agent with tools
agent = Agent(
    name="Assistant",
    instructions="You are a helpful assistant with access to weather and database tools.",
    tools=[get_weather, search_database],
    model="gpt-4.1"  # or other supported models
)
```

### Agent with MCP Server Integration

```python
from agents import Agent
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from contextlib import AsyncExitStack

class AgentWithMCP:
    def __init__(self):
        self.session: ClientSession | None = None
        self.exit_stack = AsyncExitStack()
        self.agent: Agent | None = None

    async def connect_to_mcp_server(self, server_script_path: str):
        """Connect to an MCP server and initialize agent with its tools."""
        # Setup MCP connection
        server_params = StdioServerParameters(
            command="python",
            args=[server_script_path],
            env=None
        )

        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        stdio, write = stdio_transport
        self.session = await self.exit_stack.enter_async_context(
            ClientSession(stdio, write)
        )

        await self.session.initialize()

        # List available MCP tools
        response = await self.session.list_tools()
        mcp_tools = response.tools

        # Create agent with MCP server reference
        self.agent = Agent(
            name="MCP Assistant",
            instructions="You are an assistant with access to MCP tools.",
            mcp_servers=[self.session],  # Pass MCP session
            model="gpt-4.1"
        )

        return [tool.name for tool in mcp_tools]

    async def cleanup(self):
        """Clean up MCP connection."""
        await self.exit_stack.aclose()
```

---

## 2. Executing Agent with Conversation History

### Synchronous Execution

```python
from agents import Runner, Agent

def execute_agent_sync(agent: Agent, user_input: str) -> str:
    """Execute agent synchronously (not in event loop)."""
    result = Runner.run_sync(
        agent,
        input=user_input,
        max_turns=10  # Prevent infinite loops
    )
    return result.final_output
```

### Async Execution with Session Management

```python
from agents import Runner, Agent, SQLiteSession
from typing import List, Dict

async def execute_agent_with_history(
    agent: Agent,
    user_input: str,
    session_id: str,
    db_path: str = "./sessions.db"
) -> Dict:
    """Execute agent with persistent conversation history."""

    # Initialize session for conversation memory
    session = SQLiteSession(db_path, session_id)

    try:
        # Run agent with session
        result = await Runner.run(
            agent,
            input=user_input,
            session=session,
            max_turns=10
        )

        return {
            "output": result.final_output,
            "new_items": result.new_items,
            "raw_responses": result.raw_responses
        }
    except Exception as e:
        return {
            "error": str(e),
            "output": None
        }
```

### Manual Conversation History Management

```python
from agents import Runner, Agent, RunState
from typing import List, Dict

async def execute_with_manual_history(
    agent: Agent,
    user_input: str,
    conversation_history: List[Dict]
) -> Dict:
    """Execute agent with manually managed conversation history."""

    # First turn
    if not conversation_history:
        result = await Runner.run(agent, input=user_input)
    else:
        # Resume from previous state
        # Convert history to RunState
        state = RunState(items=conversation_history)
        state.add_user_message(user_input)
        result = await Runner.run(agent, input=state)

    # Get updated conversation history
    updated_history = result.to_input_list()

    return {
        "output": result.final_output,
        "conversation_history": updated_history,
        "new_items": result.new_items
    }
```

---

## 3. Extracting Tool Calls from Agent Responses

### Accessing Tool Call Information

```python
from agents import Runner, Agent, RunResult
from typing import List, Dict

async def execute_and_extract_tool_calls(
    agent: Agent,
    user_input: str
) -> Dict:
    """Execute agent and extract detailed tool call information."""

    result: RunResult = await Runner.run(agent, input=user_input)

    # Extract tool calls from new_items
    tool_calls = []
    for item in result.new_items:
        # Check if item is a tool call
        if hasattr(item, 'type') and item.type == 'tool_use':
            tool_calls.append({
                "tool_name": item.name,
                "tool_id": item.id,
                "arguments": item.input,
                "timestamp": getattr(item, 'timestamp', None)
            })
        # Check for tool results
        elif hasattr(item, 'type') and item.type == 'tool_result':
            # Find matching tool call and add result
            for tc in tool_calls:
                if tc.get('tool_id') == item.tool_use_id:
                    tc['result'] = item.content
                    tc['is_error'] = getattr(item, 'is_error', False)

    return {
        "output": result.final_output,
        "tool_calls": tool_calls,
        "raw_responses": result.raw_responses
    }
```

### Streaming Tool Calls

```python
from agents import Runner, Agent

async def stream_agent_with_tool_tracking(
    agent: Agent,
    user_input: str
):
    """Stream agent execution and track tool calls in real-time."""

    result = await Runner.run_streamed(agent, input=user_input)

    tool_calls_log = []

    async for event in result.stream_events():
        if event.type == "tool_call_started":
            tool_calls_log.append({
                "tool_name": event.tool_name,
                "status": "started",
                "arguments": event.arguments
            })
            yield {"type": "tool_call", "data": tool_calls_log[-1]}

        elif event.type == "tool_call_completed":
            # Update the last tool call
            if tool_calls_log:
                tool_calls_log[-1]["status"] = "completed"
                tool_calls_log[-1]["result"] = event.result
            yield {"type": "tool_result", "data": event.result}

        elif event.type == "text_delta":
            yield {"type": "text", "data": event.delta}

    # Wait for completion
    await result.wait_for_completion()

    yield {
        "type": "complete",
        "output": result.final_output,
        "tool_calls": tool_calls_log
    }
```

---

## 4. Error Handling Best Practices

### Comprehensive Error Handling

```python
from agents import Runner, Agent, MaxTurnsExceeded, GuardrailTripwireTriggered
from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)

async def execute_agent_with_error_handling(
    agent: Agent,
    user_input: str,
    max_turns: int = 10
) -> Dict:
    """Execute agent with comprehensive error handling."""

    try:
        result = await Runner.run(
            agent,
            input=user_input,
            max_turns=max_turns
        )

        return {
            "success": True,
            "output": result.final_output,
            "tool_calls": extract_tool_calls(result),
            "turns_used": len(result.raw_responses)
        }

    except MaxTurnsExceeded as e:
        logger.error(f"Agent exceeded max turns: {max_turns}")
        return {
            "success": False,
            "error": "max_turns_exceeded",
            "message": f"Agent exceeded maximum allowed turns ({max_turns})",
            "partial_output": getattr(e, 'partial_result', None)
        }

    except GuardrailTripwireTriggered as e:
        logger.error(f"Guardrail triggered: {e}")
        return {
            "success": False,
            "error": "guardrail_violation",
            "message": "Safety guardrail was triggered",
            "details": str(e)
        }

    except Exception as e:
        logger.exception("Unexpected error during agent execution")
        return {
            "success": False,
            "error": "execution_error",
            "message": str(e)
        }

def extract_tool_calls(result) -> list:
    """Helper to extract tool calls from result."""
    tool_calls = []
    for item in result.new_items:
        if hasattr(item, 'type') and item.type == 'tool_use':
            tool_calls.append({
                "name": item.name,
                "arguments": item.input
            })
    return tool_calls
```

### Tool-Level Error Handling

```python
from agents import function_tool
from typing import Optional

@function_tool
def safe_database_query(query: str) -> str:
    """Query database with error handling."""
    try:
        # Simulate database query
        result = execute_query(query)
        return f"Query successful: {result}"
    except Exception as e:
        # Return error as string (sent to LLM)
        return f"Database error: {str(e)}"

# Alternative: Raise exception to fail the run
@function_tool
def strict_database_query(query: str) -> str:
    """Query database with strict error handling."""
    # This will raise and fail the entire agent run
    result = execute_query(query)  # May raise exception
    return f"Query successful: {result}"
```

### Custom Error Handlers

```python
from agents import Runner, Agent, RunConfig, MaxTurnsExceeded

async def execute_with_custom_error_handlers(
    agent: Agent,
    user_input: str
) -> Dict:
    """Execute agent with custom error handlers."""

    def handle_max_turns(error: MaxTurnsExceeded):
        """Custom handler for max turns exceeded."""
        return {
            "fallback_message": "I apologize, but I need more time to complete this task.",
            "partial_result": error.partial_result
        }

    config = RunConfig(
        max_turns=10,
        error_handlers={
            MaxTurnsExceeded: handle_max_turns
        }
    )

    result = await Runner.run(
        agent,
        input=user_input,
        run_config=config
    )

    return {
        "output": result.final_output,
        "handled_errors": getattr(result, 'handled_errors', [])
    }
```

---

## 5. Structured Response with Tool Call Logs

### Complete Response Structure

```python
from agents import Runner, Agent
from typing import List, Dict, Optional
from datetime import datetime
from pydantic import BaseModel

class ToolCallLog(BaseModel):
    """Structured tool call log entry."""
    tool_name: str
    tool_id: str
    arguments: Dict
    result: Optional[str] = None
    error: Optional[str] = None
    timestamp: str
    duration_ms: Optional[int] = None

class AgentResponse(BaseModel):
    """Structured agent response."""
    success: bool
    output: Optional[str] = None
    error: Optional[str] = None
    tool_calls: List[ToolCallLog] = []
    conversation_turns: int = 0
    total_tokens: Optional[int] = None
    model_used: str
    timestamp: str

async def execute_agent_structured(
    agent: Agent,
    user_input: str,
    session_id: Optional[str] = None
) -> AgentResponse:
    """Execute agent and return structured response with tool logs."""

    start_time = datetime.utcnow()

    try:
        result = await Runner.run(
            agent,
            input=user_input,
            max_turns=10
        )

        # Extract tool calls with timing
        tool_calls = []
        for item in result.new_items:
            if hasattr(item, 'type') and item.type == 'tool_use':
                tool_log = ToolCallLog(
                    tool_name=item.name,
                    tool_id=item.id,
                    arguments=item.input,
                    timestamp=datetime.utcnow().isoformat()
                )

                # Find corresponding result
                for result_item in result.new_items:
                    if (hasattr(result_item, 'type') and
                        result_item.type == 'tool_result' and
                        result_item.tool_use_id == item.id):
                        tool_log.result = result_item.content
                        if hasattr(result_item, 'is_error'):
                            tool_log.error = result_item.content if result_item.is_error else None

                tool_calls.append(tool_log)

        return AgentResponse(
            success=True,
            output=result.final_output,
            tool_calls=tool_calls,
            conversation_turns=len(result.raw_responses),
            model_used=agent.model or "default",
            timestamp=start_time.isoformat()
        )

    except Exception as e:
        return AgentResponse(
            success=False,
            error=str(e),
            tool_calls=[],
            conversation_turns=0,
            model_used=agent.model or "default",
            timestamp=start_time.isoformat()
        )
```

---

## 6. FastAPI Integration Example

### Complete FastAPI Endpoint

```python
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from agents import Agent, Runner, function_tool
from typing import Optional, List
import logging

app = FastAPI()
logger = logging.getLogger(__name__)

# Request/Response models
class AgentRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    max_turns: int = 10

class ToolCall(BaseModel):
    tool_name: str
    arguments: dict
    result: Optional[str] = None
    error: Optional[str] = None

class AgentResponse(BaseModel):
    success: bool
    output: Optional[str] = None
    error: Optional[str] = None
    tool_calls: List[ToolCall] = []
    turns: int = 0

# Define tools
@function_tool
def get_user_info(user_id: str) -> dict:
    """Get user information from database."""
    # Implement actual logic
    return {"user_id": user_id, "name": "John Doe"}

@function_tool
def create_task(title: str, description: str) -> dict:
    """Create a new task."""
    # Implement actual logic
    return {"task_id": "123", "title": title, "status": "created"}

# Initialize agent
agent = Agent(
    name="TaskAssistant",
    instructions="You are a helpful assistant that can manage tasks and user information.",
    tools=[get_user_info, create_task],
    model="gpt-4.1"
)

@app.post("/api/agent/execute", response_model=AgentResponse)
async def execute_agent(request: AgentRequest):
    """Execute agent with user input."""

    try:
        # Execute agent
        result = await Runner.run(
            agent,
            input=request.message,
            max_turns=request.max_turns
        )

        # Extract tool calls
        tool_calls = []
        for item in result.new_items:
            if hasattr(item, 'type') and item.type == 'tool_use':
                tool_call = ToolCall(
                    tool_name=item.name,
                    arguments=item.input
                )

                # Find result
                for result_item in result.new_items:
                    if (hasattr(result_item, 'type') and
                        result_item.type == 'tool_result' and
                        result_item.tool_use_id == item.id):
                        tool_call.result = str(result_item.content)
                        if hasattr(result_item, 'is_error') and result_item.is_error:
                            tool_call.error = str(result_item.content)

                tool_calls.append(tool_call)

        return AgentResponse(
            success=True,
            output=result.final_output,
            tool_calls=tool_calls,
            turns=len(result.raw_responses)
        )

    except Exception as e:
        logger.exception("Agent execution failed")
        raise HTTPException(
            status_code=500,
            detail=f"Agent execution failed: {str(e)}"
        )

@app.get("/api/agent/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "agent": agent.name}
```

---

## 7. MCP Client Integration Pattern (Alternative)

### Using Anthropic Claude with MCP Tools

```python
from anthropic import Anthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from contextlib import AsyncExitStack
from typing import List, Dict

class MCPAgentClient:
    """Agent client using Anthropic Claude with MCP tools."""

    def __init__(self, api_key: str):
        self.anthropic = Anthropic(api_key=api_key)
        self.session: ClientSession | None = None
        self.exit_stack = AsyncExitStack()
        self.model = "claude-sonnet-4-5"

    async def connect_to_mcp_server(self, server_script_path: str):
        """Connect to MCP server."""
        server_params = StdioServerParameters(
            command="python",
            args=[server_script_path],
            env=None
        )

        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        stdio, write = stdio_transport
        self.session = await self.exit_stack.enter_async_context(
            ClientSession(stdio, write)
        )

        await self.session.initialize()

    async def execute_with_tools(
        self,
        user_message: str,
        conversation_history: List[Dict] = None
    ) -> Dict:
        """Execute agent with MCP tools."""

        if conversation_history is None:
            conversation_history = []

        # Add user message
        messages = conversation_history + [
            {"role": "user", "content": user_message}
        ]

        # Get available tools from MCP server
        response = await self.session.list_tools()
        available_tools = [
            {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.inputSchema
            }
            for tool in response.tools
        ]

        # Call Claude API
        response = self.anthropic.messages.create(
            model=self.model,
            max_tokens=1000,
            messages=messages,
            tools=available_tools
        )

        # Process response and tool calls
        tool_calls = []
        assistant_content = []

        for content in response.content:
            if content.type == 'text':
                assistant_content.append(content)

            elif content.type == 'tool_use':
                tool_name = content.name
                tool_args = content.input
                tool_id = content.id

                # Execute tool via MCP
                try:
                    result = await self.session.call_tool(tool_name, tool_args)
                    tool_calls.append({
                        "tool_name": tool_name,
                        "arguments": tool_args,
                        "result": result.content,
                        "error": None
                    })

                    # Add to conversation
                    assistant_content.append(content)
                    messages.append({
                        "role": "assistant",
                        "content": assistant_content
                    })
                    messages.append({
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": tool_id,
                                "content": result.content
                            }
                        ]
                    })

                    # Get next response
                    response = self.anthropic.messages.create(
                        model=self.model,
                        max_tokens=1000,
                        messages=messages,
                        tools=available_tools
                    )

                except Exception as e:
                    tool_calls.append({
                        "tool_name": tool_name,
                        "arguments": tool_args,
                        "result": None,
                        "error": str(e)
                    })

        # Extract final output
        final_output = ""
        for content in response.content:
            if content.type == 'text':
                final_output += content.text

        return {
            "output": final_output,
            "tool_calls": tool_calls,
            "conversation_history": messages
        }

    async def cleanup(self):
        """Clean up resources."""
        await self.exit_stack.aclose()
```

---

## 8. Key Takeaways

### OpenAI Agents SDK Approach
- **Pros**: Built-in session management, automatic tool execution loop, structured outputs
- **Cons**: Requires OpenAI API or compatible provider, less control over tool execution flow
- **Best for**: Production applications needing robust agent orchestration

### MCP + Anthropic Approach
- **Pros**: Direct control over tool execution, works with Claude API, flexible tool integration
- **Cons**: Manual conversation management, more boilerplate code
- **Best for**: Custom workflows, Claude-specific features, fine-grained control

### Recommended Pattern for FastAPI
1. Use OpenAI Agents SDK for agent orchestration
2. Integrate MCP servers via `mcp_servers` parameter in Agent
3. Use SQLiteSession or RedisSession for conversation persistence
4. Implement comprehensive error handling with try-except blocks
5. Return structured responses with Pydantic models
6. Log tool calls for debugging and monitoring

---

## Dependencies

```txt
# requirements.txt
openai-agents>=0.10.2
mcp>=1.26.0
anthropic>=0.40.0
fastapi>=0.115.0
pydantic>=2.10.3
uvicorn[standard]>=0.32.0
python-dotenv>=1.0.1
```

## Environment Variables

```bash
# .env
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key
MCP_SERVER_PATH=/path/to/mcp/server.py
```
