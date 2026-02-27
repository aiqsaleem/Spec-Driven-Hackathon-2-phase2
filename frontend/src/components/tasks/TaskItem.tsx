'use client';

import React, { useState } from 'react';
import type { Task } from '@/types/task';
import type { TaskFormData } from '@/lib/utils/validation';
import { TaskEditForm } from './TaskEditForm';
import { DeleteConfirmDialog } from './DeleteConfirmDialog';
import { Button } from '@/components/ui/Button';

interface TaskItemProps {
  task: Task;
  onUpdate?: (taskId: string, data: TaskFormData) => Promise<void>;
  onDelete?: (taskId: string) => Promise<void>;
  onToggleComplete?: (taskId: string, completed: boolean) => Promise<void>;
}

export const TaskItem: React.FC<TaskItemProps> = ({ task, onUpdate, onDelete, onToggleComplete }) => {
  const [isEditing, setIsEditing] = useState(false);
  const [isUpdating, setIsUpdating] = useState(false);
  const [showDeleteDialog, setShowDeleteDialog] = useState(false);
  const [isToggling, setIsToggling] = useState(false);
  const [localCompleted, setLocalCompleted] = useState(task.completed);

  const handleEdit = () => {
    setIsEditing(true);
  };

  const handleCancel = () => {
    setIsEditing(false);
  };

  const handleSubmit = async (data: TaskFormData) => {
    if (!onUpdate) return;

    setIsUpdating(true);
    try {
      await onUpdate(task.id, data);
      setIsEditing(false);
    } catch (error) {
      throw error; // Let TaskEditForm handle the error display
    } finally {
      setIsUpdating(false);
    }
  };

  const handleDeleteClick = () => {
    setShowDeleteDialog(true);
  };

  const handleDeleteCancel = () => {
    setShowDeleteDialog(false);
  };

  const handleDeleteConfirm = async () => {
    if (!onDelete) return;
    await onDelete(task.id);
    setShowDeleteDialog(false);
  };

  const handleToggleComplete = async () => {
    if (!onToggleComplete || isToggling) return;

    const previousCompleted = localCompleted;
    const newCompleted = !localCompleted;

    // Optimistic UI update
    setLocalCompleted(newCompleted);
    setIsToggling(true);

    try {
      await onToggleComplete(task.id, newCompleted);
    } catch (error) {
      // Revert on error
      setLocalCompleted(previousCompleted);
    } finally {
      setIsToggling(false);
    }
  };

  if (isEditing) {
    return (
      <div className="bg-white border border-gray-200 rounded-lg p-4">
        <h4 className="text-sm font-medium text-gray-700 mb-4">Edit Task</h4>
        <TaskEditForm
          task={task}
          onSubmit={handleSubmit}
          onCancel={handleCancel}
          isSubmitting={isUpdating}
        />
      </div>
    );
  }

  return (
    <>
      <div className="bg-white border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
        <div className="flex items-start gap-3">
          <input
            type="checkbox"
            checked={localCompleted}
            onChange={handleToggleComplete}
            disabled={isToggling}
            className="mt-1 h-5 w-5 rounded border-gray-300 text-blue-600 focus:ring-blue-500 cursor-pointer disabled:cursor-not-allowed disabled:opacity-50"
            aria-label={`Mark "${task.title}" as ${localCompleted ? 'incomplete' : 'complete'}`}
          />
          <div className="flex-1 min-w-0">
            <h3 className={`text-lg font-medium ${localCompleted ? 'line-through text-gray-500' : 'text-gray-900'}`}>
              {task.title}
            </h3>
            {task.description && (
              <p className="mt-1 text-sm text-gray-600 line-clamp-2">
                {task.description}
              </p>
            )}
            <div className="mt-2 flex flex-wrap gap-2 items-center">
              <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                task.category === 'work' ? 'bg-blue-100 text-blue-800' :
                task.category === 'personal' ? 'bg-purple-100 text-purple-800' :
                task.category === 'health' ? 'bg-green-100 text-green-800' :
                'bg-yellow-100 text-yellow-800'
              }`}>
                {task.category.charAt(0).toUpperCase() + task.category.slice(1)}
              </span>
              <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                task.priority === 'high' ? 'bg-red-100 text-red-800' :
                task.priority === 'medium' ? 'bg-orange-100 text-orange-800' :
                'bg-gray-100 text-gray-800'
              }`}>
                {task.priority.charAt(0).toUpperCase() + task.priority.slice(1)} Priority
              </span>
              <span className="text-xs text-gray-400">
                Created {new Date(task.createdAt).toLocaleDateString()}
              </span>
            </div>
          </div>
          {localCompleted && (
            <svg
              className="h-6 w-6 text-green-500 flex-shrink-0"
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path
                fillRule="evenodd"
                d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                clipRule="evenodd"
              />
            </svg>
          )}
        </div>
        <div className="mt-4 flex gap-2">
          <Button
            variant="secondary"
            onClick={handleEdit}
            className="text-sm"
          >
            Edit
          </Button>
          <Button
            variant="danger"
            onClick={handleDeleteClick}
            className="text-sm"
          >
            Delete
          </Button>
        </div>
      </div>

      <DeleteConfirmDialog
        taskTitle={task.title}
        onConfirm={handleDeleteConfirm}
        onCancel={handleDeleteCancel}
        isOpen={showDeleteDialog}
      />
    </>
  );
};
