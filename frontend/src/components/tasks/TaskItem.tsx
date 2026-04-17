'use client';

import React, { useState, useEffect } from 'react';
import type { Task } from '@/types/task';
import type { TaskFormData } from '@/lib/utils/validation';
import { TaskEditForm } from './TaskEditForm';
import { DeleteConfirmDialog } from './DeleteConfirmDialog';
import { Button } from '@/components/ui/Button';
import { TasksApi } from '@/lib/api/tasks';
import { createApiClient } from '@/lib/api/client';
import { getToken } from '@/lib/auth/session';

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
  const [downloadError, setDownloadError] = useState<string | null>(null);

  // Sync localCompleted with task.completed when prop changes
  useEffect(() => {
    setLocalCompleted(task.completed);
  }, [task.completed]);

  const apiClient = createApiClient({
    baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8002',
    getToken,
    onUnauthorized: () => {},
  });

  const tasksApi = new TasksApi(apiClient);

  const handleDownloadFile = async () => {
    if (!task.fileName) return;

    setDownloadError(null);
    try {
      const blob = await tasksApi.downloadAttachment(task.id);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = task.fileName;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      setDownloadError('Failed to download file');
      console.error('Download error:', error);
    }
  };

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

    // Prevent unchecking completed tasks (immutable once completed)
    if (localCompleted) return;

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
            disabled={isToggling || localCompleted}
            className="mt-1 h-5 w-5 rounded border-gray-300 text-blue-600 focus:ring-blue-500 cursor-pointer disabled:cursor-not-allowed disabled:opacity-50"
            aria-label={`Mark "${task.title}" as ${localCompleted ? 'complete (locked)' : 'complete'}`}
            title={localCompleted ? 'Completed tasks cannot be unchecked' : 'Mark as complete'}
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
              {task.fileName && (
                <button
                  onClick={handleDownloadFile}
                  className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-indigo-100 text-indigo-800 hover:bg-indigo-200 transition-colors"
                  title={`Download ${task.fileName}`}
                >
                  <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13" />
                  </svg>
                  {task.fileName}
                </button>
              )}
            </div>
            {downloadError && (
              <p className="mt-2 text-xs text-red-600">{downloadError}</p>
            )}
          </div>
          {localCompleted && (
            <div className="flex flex-col items-center gap-1">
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
              <svg
                className="h-4 w-4 text-gray-400 flex-shrink-0"
                fill="currentColor"
                viewBox="0 0 20 20"
                title="Task is locked"
              >
                <path
                  fillRule="evenodd"
                  d="M5 9V7a5 5 0 0110 0v2a2 2 0 012 2v5a2 2 0 01-2 2H5a2 2 0 01-2-2v-5a2 2 0 012-2zm8-2v2H7V7a3 3 0 016 0z"
                  clipRule="evenodd"
                />
              </svg>
            </div>
          )}
        </div>
        <div className="mt-4 flex gap-2">
          <Button
            variant="secondary"
            onClick={handleEdit}
            className="text-sm"
            disabled={localCompleted}
            title={localCompleted ? 'Completed tasks cannot be edited' : 'Edit task'}
          >
            Edit
          </Button>
          <Button
            variant="danger"
            onClick={handleDeleteClick}
            className="text-sm"
            disabled={localCompleted}
            title={localCompleted ? 'Completed tasks cannot be deleted' : 'Delete task'}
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
