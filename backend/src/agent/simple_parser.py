import re
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List


class SimpleTaskParser:
    """
    Simple pattern-based task parser for when OpenAI API is not available.

    Parses natural language commands to extract task information.
    """

    def parse_message(self, message: str) -> Dict[str, Any]:
        """
        Parse a user message and extract intent and parameters.

        Returns:
            Dict with 'intent' and extracted parameters
        """
        message_lower = message.lower().strip()

        # Check if message contains document text (starts with [From filename])
        if message.startswith('[From ') and ']' in message:
            # Extract document content
            doc_content = message.split(']', 1)[1].strip() if ']' in message else message

            # Try to extract multiple tasks from document
            tasks = self._extract_multiple_tasks(doc_content)
            if len(tasks) > 1:
                return {
                    'intent': 'create_multiple_tasks',
                    'tasks': tasks
                }
            elif len(tasks) == 1:
                return {
                    'intent': 'create_task',
                    **tasks[0]
                }

        # Check for task creation intent
        if self._is_create_task(message_lower):
            return self._parse_create_task(message)

        # Check for list tasks intent
        if self._is_list_tasks(message_lower):
            return {'intent': 'list_tasks'}

        # Check for complete task intent
        if self._is_complete_task(message_lower):
            return {'intent': 'complete_task', 'task_reference': message}

        # Check for update task intent
        if self._is_update_task(message_lower):
            return {'intent': 'update_task', 'task_reference': message}

        # Check for delete task intent
        if self._is_delete_task(message_lower):
            return {'intent': 'delete_task', 'task_reference': message}

        # Default: treat as task creation
        return self._parse_create_task(message)

    def _is_create_task(self, message: str) -> bool:
        """Check if message is a task creation command."""
        create_patterns = [
            r'\b(add|create|make|new)\b.*\b(task|todo|item)\b',
            r'\b(remind|remember)\b.*\bto\b',
            r'\btask\b.*:',
        ]
        return any(re.search(pattern, message) for pattern in create_patterns)

    def _is_list_tasks(self, message: str) -> bool:
        """Check if message is asking to list tasks."""
        list_patterns = [
            r'\b(show|list|get|what|display)\b.*(task|todo|list)',
            r'\bmy\b.*(task|todo)',
            r'\bwhat.*\b(task|todo)',
        ]
        return any(re.search(pattern, message) for pattern in list_patterns)

    def _is_complete_task(self, message: str) -> bool:
        """Check if message is asking to complete a task."""
        complete_patterns = [
            r'\b(complete|finish|done|mark)\b',
            r'\bcheck\b.*\boff\b',
        ]
        return any(re.search(pattern, message) for pattern in complete_patterns)

    def _is_update_task(self, message: str) -> bool:
        """Check if message is asking to update a task."""
        update_patterns = [
            r'\b(update|change|edit|modify)\b.*\btask\b',
        ]
        return any(re.search(pattern, message) for pattern in update_patterns)

    def _is_delete_task(self, message: str) -> bool:
        """Check if message is asking to delete a task."""
        delete_patterns = [
            r'\b(delete|remove)\b.*\btask\b',
        ]
        return any(re.search(pattern, message) for pattern in delete_patterns)

    def _parse_create_task(self, message: str) -> Dict[str, Any]:
        """Extract task details from a creation message."""
        # Extract title
        title = self._extract_title(message)

        # Extract category
        category = self._extract_category(message)

        # Extract priority
        priority = self._extract_priority(message)

        # Extract due date
        due_date = self._extract_due_date(message)

        return {
            'intent': 'create_task',
            'title': title,
            'category': category,
            'priority': priority,
            'due_date': due_date,
            'description': None
        }

    def _extract_title(self, message: str) -> str:
        """Extract task title from message."""
        # Remove common prefixes
        title = re.sub(r'^(add|create|make|new)\s+(a\s+)?(task|todo|item)\s+(to\s+)?', '', message, flags=re.IGNORECASE)
        title = re.sub(r'^(remind|remember)\s+me\s+to\s+', '', title, flags=re.IGNORECASE)
        title = re.sub(r'^task\s*:\s*', '', title, flags=re.IGNORECASE)

        # Remove category/priority/date mentions from title
        title = re.sub(r'\s+(work|personal|health|learning)\s+task', '', title, flags=re.IGNORECASE)
        title = re.sub(r'\s+(high|medium|low)\s+priority', '', title, flags=re.IGNORECASE)
        title = re.sub(r'\s+(tomorrow|today|next week)', '', title, flags=re.IGNORECASE)

        return title.strip() or "New Task"

    def _extract_category(self, message: str) -> str:
        """Extract category from message."""
        message_lower = message.lower()
        if 'work' in message_lower:
            return 'work'
        elif 'health' in message_lower:
            return 'health'
        elif 'learning' in message_lower or 'study' in message_lower:
            return 'learning'
        else:
            return 'personal'

    def _extract_priority(self, message: str) -> str:
        """Extract priority from message."""
        message_lower = message.lower()
        if 'high priority' in message_lower or 'urgent' in message_lower or 'important' in message_lower:
            return 'high'
        elif 'low priority' in message_lower:
            return 'low'
        else:
            return 'medium'

    def _extract_due_date(self, message: str) -> Optional[str]:
        """Extract due date from message."""
        message_lower = message.lower()

        # Check for "tomorrow"
        if 'tomorrow' in message_lower:
            due = datetime.now() + timedelta(days=1)
            return due.replace(hour=9, minute=0, second=0).isoformat()

        # Check for "today"
        if 'today' in message_lower:
            due = datetime.now()
            return due.replace(hour=17, minute=0, second=0).isoformat()

        # Check for "next week"
        if 'next week' in message_lower:
            due = datetime.now() + timedelta(days=7)
            return due.replace(hour=9, minute=0, second=0).isoformat()

        return None

    def _extract_multiple_tasks(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract multiple tasks from document text.

        Looks for:
        - Numbered lists (1., 2., 3. or 1), 2), 3))
        - Bullet points (-, *, •)
        - Line-separated items

        Returns list of task dictionaries.
        """
        tasks = []

        # Split by common task separators
        # First try numbered lists
        numbered_pattern = r'(?:^|\n)\s*(\d+[\.\)])\s+(.+?)(?=\n\s*\d+[\.\)]|\Z)'
        numbered_matches = re.findall(numbered_pattern, text, re.DOTALL | re.MULTILINE)

        if numbered_matches and len(numbered_matches) >= 2:
            # Found numbered list
            for _, task_text in numbered_matches:
                task = self._parse_single_task_from_text(task_text.strip())
                if task:
                    tasks.append(task)
            return tasks

        # Try bullet points
        bullet_pattern = r'(?:^|\n)\s*[-*•]\s+(.+?)(?=\n\s*[-*•]|\Z)'
        bullet_matches = re.findall(bullet_pattern, text, re.DOTALL | re.MULTILINE)

        if bullet_matches and len(bullet_matches) >= 2:
            # Found bullet list
            for task_text in bullet_matches:
                task = self._parse_single_task_from_text(task_text.strip())
                if task:
                    tasks.append(task)
            return tasks

        # Try line-separated tasks (each line is a task)
        lines = [line.strip() for line in text.split('\n') if line.strip()]

        # Filter out lines that look like headers or metadata
        task_lines = []
        for line in lines:
            # Skip very short lines, headers, or metadata-looking lines
            if len(line) < 5:
                continue
            if line.lower().startswith(('title:', 'date:', 'author:', 'page ', 'pending', 'completed')):
                continue
            if re.match(r'^[A-Z\s]+$', line):  # Skip all-caps headers
                continue
            task_lines.append(line)

        # If we have multiple task-like lines, treat each as a task
        if len(task_lines) >= 2:
            for line in task_lines:
                task = self._parse_single_task_from_text(line)
                if task:
                    tasks.append(task)

        return tasks

    def _parse_single_task_from_text(self, text: str) -> Optional[Dict[str, Any]]:
        """Parse a single task from a line of text."""
        if not text or len(text) < 3:
            return None

        # Limit title length
        title = text[:500] if len(text) <= 500 else text[:497] + '...'
        description = text if len(text) > 500 else None

        # Extract category
        category = self._extract_category(text)

        # Extract priority
        priority = self._extract_priority(text)

        # Extract due date
        due_date = self._extract_due_date(text)

        return {
            'title': title,
            'description': description,
            'category': category,
            'priority': priority,
            'due_date': due_date
        }
