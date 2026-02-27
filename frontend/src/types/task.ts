export type TaskCategory = 'work' | 'personal' | 'health' | 'learning';
export type TaskPriority = 'high' | 'medium' | 'low';

export interface Task {
  id: string;              // UUID from backend
  userId: string;          // UUID of task owner
  title: string;           // Task title (1-500 chars)
  description: string | null;  // Optional description (max 5000 chars)
  completed: boolean;      // Completion status
  category: TaskCategory;  // Task category
  priority: TaskPriority;  // Task priority
  createdAt: string;       // ISO 8601 timestamp
  updatedAt: string;       // ISO 8601 timestamp
}
