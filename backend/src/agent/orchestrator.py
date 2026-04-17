from openai import OpenAI
from sqlmodel import Session
from uuid import UUID
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import os

from src.agent.config import AgentConfig
from src.agent.simple_parser import SimpleTaskParser
from src.core.conversation_helpers import (
    get_conversation_history,
    format_messages_for_agent,
    get_next_sequence_number
)
from src.models.conversation import Conversation
from src.models.message import Message
from src.models.tool_call import ToolCall


# Define available tools for OpenAI function calling
AVAILABLE_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Create a new task for the user",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "Task title (required, 1-500 chars)"
                    },
                    "description": {
                        "type": "string",
                        "description": "Task description (optional)"
                    },
                    "category": {
                        "type": "string",
                        "enum": ["work", "personal", "health", "learning"],
                        "description": "Task category"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["high", "medium", "low"],
                        "description": "Task priority"
                    },
                    "due_date": {
                        "type": "string",
                        "description": "Due date in ISO 8601 format (e.g., 2026-04-20T10:00:00Z)"
                    }
                },
                "required": ["title"]
            }
        }
    }
]


class AgentOrchestrator:
    """
    Orchestrates AI agent execution with conversation history reconstruction.

    Implements stateless architecture by reconstructing conversation context
    from database on each request and persisting all interactions.

    Supports both OpenAI API mode and fallback pattern-based mode.
    """

    def __init__(self):
        self.config = AgentConfig

        # Check if OpenAI API key is available
        api_key = os.getenv('OPENAI_API_KEY')
        self.has_openai_key = bool(api_key and api_key != 'your_openai_api_key_here')

        if self.has_openai_key:
            try:
                self.client = OpenAI(api_key=api_key)
            except:
                self.has_openai_key = False
                self.client = None
        else:
            self.client = None

        # Fallback parser for when OpenAI is not available
        self.simple_parser = SimpleTaskParser()

    def _execute_tool(self, tool_name: str, tool_args: dict, user_id: UUID, session: Session) -> dict:
        """Execute a tool function and return the result."""
        if tool_name == "add_task":
            from src.models.task import Task

            try:
                # Validate and parse arguments
                raw_title = tool_args.get("title")
                raw_description = tool_args.get("description")

                # Validate title length (max 500 chars in database)
                if raw_title and len(raw_title) > 500:
                    title = raw_title[:497] + '...'
                    # Move full text to description if description is empty
                    description = raw_description or raw_title
                else:
                    title = raw_title
                    description = raw_description

                category = tool_args.get("category", "personal")
                priority = tool_args.get("priority", "medium")
                due_date_str = tool_args.get("due_date")

                # Parse due_date if provided
                parsed_due_date = None
                if due_date_str:
                    try:
                        parsed_due_date = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
                    except ValueError:
                        return {
                            "error": "Invalid due_date format",
                            "isError": True
                        }

                # Create task
                new_task = Task(
                    user_id=user_id,
                    title=title,
                    description=description,
                    category=category,
                    priority=priority,
                    due_date=parsed_due_date,
                    completed=False
                )

                session.add(new_task)
                session.commit()
                session.refresh(new_task)

                return {
                    "id": str(new_task.id),
                    "title": new_task.title,
                    "description": new_task.description,
                    "category": new_task.category,
                    "priority": new_task.priority,
                    "due_date": new_task.due_date.isoformat() if new_task.due_date else None,
                    "completed": new_task.completed,
                    "message": f"Task '{title}' created successfully"
                }
            except Exception as e:
                return {
                    "error": f"Failed to create task: {str(e)}",
                    "isError": True
                }

        return {"error": f"Unknown tool: {tool_name}", "isError": True}

    async def execute_agent(
        self,
        session: Session,
        conversation_id: UUID,
        user_message: str,
        user_id: UUID
    ) -> Dict[str, Any]:
        """
        Execute agent with conversation history and persist results.

        Supports both OpenAI API mode and fallback pattern-based mode.
        """
        # Get conversation history from database
        history = get_conversation_history(
            session,
            conversation_id,
            max_tokens=self.config.MAX_CONVERSATION_TOKENS,
            max_messages=self.config.MAX_CONVERSATION_MESSAGES
        )

        # Store user message
        user_msg_seq = get_next_sequence_number(session, conversation_id)
        user_msg = Message(
            conversation_id=conversation_id,
            role="user",
            content=user_message,
            sequence_number=user_msg_seq,
            has_tool_calls=False
        )
        session.add(user_msg)
        session.commit()
        session.refresh(user_msg)

        try:
            if self.has_openai_key and self.client:
                # Use OpenAI API
                return await self._execute_with_openai(session, conversation_id, user_message, user_id, history)
            else:
                # Use fallback pattern-based parser
                return await self._execute_with_fallback(session, conversation_id, user_message, user_id)

        except Exception as e:
            session.rollback()
            raise Exception(f"Agent execution failed: {str(e)}")

    async def _execute_with_fallback(
        self,
        session: Session,
        conversation_id: UUID,
        user_message: str,
        user_id: UUID
    ) -> Dict[str, Any]:
        """Execute agent using simple pattern-based parser (no OpenAI API)."""
        # Parse user message
        parsed = self.simple_parser.parse_message(user_message)
        intent = parsed.get('intent')

        tool_calls_data = []
        response_text = ""

        # Execute based on intent
        if intent == 'create_multiple_tasks':
            # Check if user has provided preferences in this message
            user_message_lower = user_message.lower()
            has_preferences = any(keyword in user_message_lower for keyword in [
                'create them', 'add them', 'make them', 'yes', 'confirm', 'proceed'
            ])

            if not has_preferences:
                # First time seeing multiple tasks - show preview and ask for preferences
                tasks_to_create = parsed.get('tasks', [])
                response_text = f"📋 I found {len(tasks_to_create)} tasks in your document:\n\n"

                for idx, task in enumerate(tasks_to_create[:10], 1):  # Show max 10 in preview
                    title = task.get('title', 'Untitled')
                    if len(title) > 60:
                        title = title[:57] + '...'
                    response_text += f"{idx}. {title}\n"

                if len(tasks_to_create) > 10:
                    response_text += f"... and {len(tasks_to_create) - 10} more\n"

                response_text += "\n❓ Before I create these tasks, please tell me:\n"
                response_text += "• What category? (work/personal/health/learning)\n"
                response_text += "• What priority? (high/medium/low)\n"
                response_text += "• Due date? (e.g., tomorrow, next week, or leave blank for no due date)\n\n"
                response_text += "Example: 'Create them as work tasks with high priority due tomorrow'"
            else:
                # User confirmed - extract preferences and create tasks
                category = 'personal'
                priority = 'medium'
                due_date = None

                # Extract category from current message
                if 'work' in user_message_lower:
                    category = 'work'
                elif 'health' in user_message_lower:
                    category = 'health'
                elif 'learning' in user_message_lower or 'study' in user_message_lower:
                    category = 'learning'

                # Extract priority from current message
                if 'high' in user_message_lower or 'urgent' in user_message_lower or 'important' in user_message_lower:
                    priority = 'high'
                elif 'low' in user_message_lower:
                    priority = 'low'

                # Extract due date from current message
                if 'tomorrow' in user_message_lower:
                    from datetime import timedelta
                    due = datetime.now() + timedelta(days=1)
                    due_date = due.replace(hour=9, minute=0, second=0).isoformat()
                elif 'today' in user_message_lower:
                    due = datetime.now()
                    due_date = due.replace(hour=17, minute=0, second=0).isoformat()
                elif 'next week' in user_message_lower:
                    from datetime import timedelta
                    due = datetime.now() + timedelta(days=7)
                    due_date = due.replace(hour=9, minute=0, second=0).isoformat()

                # Get previous messages to find the document text
                from src.core.conversation_helpers import get_conversation_history
                history = get_conversation_history(session, conversation_id, max_messages=10)

                # Find the last message with document text
                document_text = None
                for msg in reversed(history):
                    if msg.role == 'user' and msg.content.startswith('[From ') and ']' in msg.content:
                        document_text = msg.content
                        break

                if document_text:
                    # Re-parse tasks from document
                    reparsed = self.simple_parser.parse_message(document_text)
                    tasks_to_create = reparsed.get('tasks', [])

                    created_count = 0
                    failed_count = 0

                    for task_data in tasks_to_create:
                        tool_args = {
                            'title': task_data.get('title', 'New Task'),
                            'description': task_data.get('description'),
                            'category': category,  # Use user's preference
                            'priority': priority,   # Use user's preference
                            'due_date': due_date    # Use user's preference
                        }

                        start_time = datetime.utcnow()
                        tool_result = self._execute_tool('add_task', tool_args, user_id, session)
                        end_time = datetime.utcnow()

                        if not tool_result.get('isError'):
                            created_count += 1
                        else:
                            failed_count += 1

                        # Store tool call for each task
                        assistant_msg_seq = get_next_sequence_number(session, conversation_id)
                        assistant_msg = Message(
                            conversation_id=conversation_id,
                            role="assistant",
                            content=f"Creating task: {tool_args['title'][:50]}...",
                            sequence_number=assistant_msg_seq,
                            has_tool_calls=True
                        )
                        session.add(assistant_msg)
                        session.commit()
                        session.refresh(assistant_msg)

                        tool_call_record = ToolCall(
                            message_id=assistant_msg.id,
                            tool_name='add_task',
                            tool_input=tool_args,
                            tool_output=tool_result,
                            status='completed' if not tool_result.get('isError') else 'failed',
                            execution_time_ms=int((end_time - start_time).total_seconds() * 1000),
                            call_sequence=created_count + failed_count - 1,
                            created_at=start_time,
                            completed_at=end_time
                        )
                        session.add(tool_call_record)
                        session.commit()

                        tool_calls_data.append({
                            'tool_name': 'add_task',
                            'tool_input': tool_args,
                            'tool_output': tool_result,
                            'status': tool_call_record.status
                        })

                    # Generate summary response
                    if created_count > 0:
                        response_text = f"✅ Successfully created {created_count} {category} task{'s' if created_count != 1 else ''} with {priority} priority!"
                        if failed_count > 0:
                            response_text += f" ({failed_count} failed)"
                    else:
                        response_text = "❌ Failed to create tasks. Please try again."
                else:
                    response_text = "❌ I couldn't find the document text. Please upload the document again."

        elif intent == 'create_task':
            # Extract and validate title/description
            raw_title = parsed.get('title', 'New Task')

            # If title is too long, truncate and move excess to description
            if len(raw_title) > 500:
                title = raw_title[:497] + '...'
                description = raw_title
            else:
                title = raw_title
                description = parsed.get('description')

            # Execute add_task tool
            tool_args = {
                'title': title,
                'description': description,
                'category': parsed.get('category', 'personal'),
                'priority': parsed.get('priority', 'medium'),
                'due_date': parsed.get('due_date')
            }

            start_time = datetime.utcnow()
            tool_result = self._execute_tool('add_task', tool_args, user_id, session)
            end_time = datetime.utcnow()

            # Store tool call
            assistant_msg_seq = get_next_sequence_number(session, conversation_id)
            assistant_msg = Message(
                conversation_id=conversation_id,
                role="assistant",
                content="Creating task...",
                sequence_number=assistant_msg_seq,
                has_tool_calls=True
            )
            session.add(assistant_msg)
            session.commit()
            session.refresh(assistant_msg)

            tool_call_record = ToolCall(
                message_id=assistant_msg.id,
                tool_name='add_task',
                tool_input=tool_args,
                tool_output=tool_result,
                status='completed' if not tool_result.get('isError') else 'failed',
                execution_time_ms=int((end_time - start_time).total_seconds() * 1000),
                call_sequence=0,
                created_at=start_time,
                completed_at=end_time
            )
            session.add(tool_call_record)
            session.commit()

            tool_calls_data.append({
                'tool_name': 'add_task',
                'tool_input': tool_args,
                'tool_output': tool_result,
                'status': tool_call_record.status
            })

            # Generate response
            if tool_result.get('isError'):
                response_text = f"Sorry, I couldn't create the task: {tool_result.get('error')}"
            else:
                task_title = tool_result.get('title', 'the task')
                response_text = f"✅ I've created the task '{task_title}' for you"
                if tool_result.get('category'):
                    response_text += f" in the {tool_result.get('category')} category"
                if tool_result.get('due_date'):
                    response_text += f" with a due date"
                response_text += "!"

        elif intent == 'list_tasks':
            response_text = "To view your tasks, please check the dashboard. I'm currently running in simple mode without full AI capabilities."

        else:
            response_text = f"I understand you want to work with tasks. In simple mode, I can help you create tasks. Try saying:\n\n• 'Add a task to buy groceries'\n• 'Create a work task to finish report'\n• 'Remind me to call John tomorrow'"

        # Store final assistant message
        final_msg_seq = get_next_sequence_number(session, conversation_id)
        final_msg = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=response_text,
            sequence_number=final_msg_seq,
            has_tool_calls=False
        )
        session.add(final_msg)

        # Update conversation timestamp
        conversation = session.get(Conversation, conversation_id)
        if conversation:
            conversation.updated_at = datetime.utcnow()
            session.add(conversation)

        session.commit()
        session.refresh(final_msg)

        return {
            "conversation_id": str(conversation_id),
            "message": response_text,
            "tool_calls": tool_calls_data,
            "message_id": str(final_msg.id)
        }

    async def _execute_with_openai(
        self,
        session: Session,
        conversation_id: UUID,
        user_message: str,
        user_id: UUID,
        history: List[Message]
    ) -> Dict[str, Any]:
        """Execute agent using OpenAI API."""
        # Format messages for OpenAI API
        messages = format_messages_for_agent(history)
        messages.append({"role": "user", "content": user_message})

        # Add system message
        messages.insert(0, {
            "role": "system",
            "content": self.config.AGENT_INSTRUCTIONS
        })

        # Execute agent with tool calling support
        response = self.client.chat.completions.create(
            model=self.config.MODEL,
            messages=messages,
            tools=AVAILABLE_TOOLS,
            tool_choice="auto",
            temperature=self.config.TEMPERATURE,
            max_tokens=self.config.MAX_TOKENS
        )

        assistant_message = response.choices[0].message
        assistant_content = assistant_message.content or ""
        tool_calls_data = []

        # Check if agent wants to call tools
        if assistant_message.tool_calls:
            # Store assistant message with tool calls
            assistant_msg_seq = get_next_sequence_number(session, conversation_id)
            assistant_msg = Message(
                conversation_id=conversation_id,
                role="assistant",
                content=assistant_content or "Calling tools...",
                sequence_number=assistant_msg_seq,
                has_tool_calls=True,
                token_count=response.usage.total_tokens if response.usage else None
            )
            session.add(assistant_msg)
            session.commit()
            session.refresh(assistant_msg)

            # Execute each tool call
            for idx, tool_call in enumerate(assistant_message.tool_calls):
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)

                # Log tool call start
                tool_call_record = ToolCall(
                    message_id=assistant_msg.id,
                    tool_name=tool_name,
                    tool_input=tool_args,
                    status="running",
                    call_sequence=idx,
                    created_at=datetime.utcnow()
                )
                session.add(tool_call_record)
                session.commit()
                session.refresh(tool_call_record)

                # Execute tool
                start_time = datetime.utcnow()
                tool_result = self._execute_tool(tool_name, tool_args, user_id, session)
                end_time = datetime.utcnow()
                execution_time = int((end_time - start_time).total_seconds() * 1000)

                # Update tool call record
                tool_call_record.tool_output = tool_result
                tool_call_record.status = "failed" if tool_result.get("isError") else "completed"
                tool_call_record.execution_time_ms = execution_time
                tool_call_record.completed_at = end_time
                if tool_result.get("isError"):
                    tool_call_record.error_message = tool_result.get("error")
                session.add(tool_call_record)
                session.commit()

                tool_calls_data.append({
                    "tool_name": tool_name,
                    "tool_input": tool_args,
                    "tool_output": tool_result,
                    "status": tool_call_record.status
                })

            # Get final response from agent after tool execution
            messages.append({
                "role": "assistant",
                "content": assistant_content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in assistant_message.tool_calls
                ]
            })

            # Add tool results
            for idx, tool_call in enumerate(assistant_message.tool_calls):
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(tool_calls_data[idx]["tool_output"])
                })

            # Get final response
            final_response = self.client.chat.completions.create(
                model=self.config.MODEL,
                messages=messages,
                temperature=self.config.TEMPERATURE,
                max_tokens=self.config.MAX_TOKENS
            )

            final_content = final_response.choices[0].message.content or ""

            # Store final assistant message
            final_msg_seq = get_next_sequence_number(session, conversation_id)
            final_msg = Message(
                conversation_id=conversation_id,
                role="assistant",
                content=final_content,
                sequence_number=final_msg_seq,
                has_tool_calls=False
            )
            session.add(final_msg)
            session.commit()
            session.refresh(final_msg)

            assistant_content = final_content
            assistant_msg = final_msg
        else:
            # No tool calls, just store the response
            assistant_msg_seq = get_next_sequence_number(session, conversation_id)
            assistant_msg = Message(
                conversation_id=conversation_id,
                role="assistant",
                content=assistant_content,
                sequence_number=assistant_msg_seq,
                has_tool_calls=False,
                token_count=response.usage.total_tokens if response.usage else None
            )
            session.add(assistant_msg)
            session.commit()
            session.refresh(assistant_msg)

        # Update conversation timestamp
        conversation = session.get(Conversation, conversation_id)
        if conversation:
            conversation.updated_at = datetime.utcnow()
            session.add(conversation)
            session.commit()

        return {
            "conversation_id": str(conversation_id),
            "message": assistant_content,
            "tool_calls": tool_calls_data,
            "message_id": str(assistant_msg.id)
        }

    def create_conversation(
        self,
        session: Session,
        user_id: UUID,
        title: Optional[str] = None
    ) -> Conversation:
        """
        Create a new conversation for a user.
        """
        conversation = Conversation(
            user_id=user_id,
            title=title or "New Conversation",
            model=self.config.MODEL
        )
        session.add(conversation)
        session.commit()
        session.refresh(conversation)
        return conversation
