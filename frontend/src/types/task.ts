export type TaskCategory = 'work' | 'personal' | 'health' | 'learning';
export type TaskPriority = 'high' | 'medium' | 'low';

export interface Task {
  id: string;              // UUID from backend
  userId: string;          // UUID of task owner (maps to user_id)
  title: string;           // Task title (1-500 chars)
  description: string | null;  // Optional description (max 5000 chars)
  completed: boolean;      // Completion status
  completedAt: string | null;  // ISO 8601 timestamp when task was completed (maps to completed_at)
  dueDate: string | null;  // ISO 8601 timestamp for due date (maps to due_date)
  category: TaskCategory;  // Task category
  priority: TaskPriority;  // Task priority
  fileName: string | null; // Attached file name (maps to file_name)
  filePath: string | null; // Attached file path (maps to file_path)
  fileSize: number | null; // Attached file size in bytes (maps to file_size)
  fileType: string | null; // Attached file MIME type (maps to file_type)
  createdAt: string;       // ISO 8601 timestamp (maps to created_at)
  updatedAt: string;       // ISO 8601 timestamp (maps to updated_at)
}
