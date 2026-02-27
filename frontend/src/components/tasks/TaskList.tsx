'use client';

import React from 'react';
import type { Task } from '@/types/task';
import type { TaskFormData } from '@/lib/utils/validation';
import { TaskItem } from './TaskItem';

interface TaskListProps {
  tasks: Task[];
  onUpdate?: (taskId: string, data: TaskFormData) => Promise<void>;
  onDelete?: (taskId: string) => Promise<void>;
  onToggleComplete?: (taskId: string, completed: boolean) => Promise<void>;
}

export const TaskList: React.FC<TaskListProps> = ({ tasks, onUpdate, onDelete, onToggleComplete }) => {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-1 md:grid-cols-2 lg:grid-cols-3">
      {tasks.map((task) => (
        <TaskItem
          key={task.id}
          task={task}
          onUpdate={onUpdate}
          onDelete={onDelete}
          onToggleComplete={onToggleComplete}
        />
      ))}
    </div>
  );
};
