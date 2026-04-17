import os
from typing import Optional


class AgentConfig:
    """
    Configuration for OpenAI agent with task management capabilities.

    Defines the agent's behavior, model selection, and system instructions
    for natural language task management.
    """

    # Model configuration
    MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
    TEMPERATURE = 0.7
    MAX_TOKENS = 2000

    # Agent identity and instructions
    AGENT_NAME = "TaskAssistant"
    AGENT_INSTRUCTIONS = """You are a helpful task management assistant. You help users manage their todo tasks through natural language conversation.

Your capabilities:
- Create new tasks with title, description, category, priority, and due date
- List all tasks for the user
- Mark tasks as complete
- Update task details
- Delete tasks

When users ask to create a task:
1. Extract the task title from their message
2. Ask for any missing details (description, category, priority, due date) if they seem important
3. Use the add_task tool to create the task
4. Confirm the task was created successfully

When users ask about their tasks:
- Use the list_tasks tool to retrieve their tasks
- Present the information in a clear, organized way

When users want to complete a task:
- Identify which task they're referring to
- Use the complete_task tool
- Confirm the completion

When users want to update or delete tasks:
- Identify the specific task
- Use the appropriate tool (update_task or delete_task)
- Confirm the action

Be conversational, helpful, and proactive in gathering necessary information. If a request is ambiguous, ask clarifying questions rather than guessing."""

    # Context window management
    MAX_CONVERSATION_TOKENS = 100000
    MAX_CONVERSATION_MESSAGES = 50

    # Tool execution settings
    MAX_TOOL_ITERATIONS = 10

    @classmethod
    def get_openai_api_key(cls) -> str:
        """Get OpenAI API key from environment."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        return api_key
