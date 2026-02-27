'use client';

import React, { useState } from 'react';
import { Button } from '@/components/ui/Button';

interface DeleteConfirmDialogProps {
  taskTitle: string;
  onConfirm: () => Promise<void>;
  onCancel: () => void;
  isOpen: boolean;
}

export function DeleteConfirmDialog({
  taskTitle,
  onConfirm,
  onCancel,
  isOpen,
}: DeleteConfirmDialogProps) {
  const [isDeleting, setIsDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!isOpen) return null;

  const handleConfirm = async () => {
    setIsDeleting(true);
    setError(null);

    try {
      await onConfirm();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Failed to delete task. Please try again.'
      );
      setIsDeleting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-2">
          Delete Task
        </h3>
        <p className="text-sm text-gray-600 mb-4">
          Are you sure you want to delete "{taskTitle}"? This action cannot be undone.
        </p>

        {error && (
          <div className="mb-4 text-sm text-red-600 bg-red-50 border border-red-200 rounded-md p-3">
            {error}
          </div>
        )}

        <div className="flex gap-3 justify-end">
          <Button
            variant="secondary"
            onClick={onCancel}
            disabled={isDeleting}
          >
            Cancel
          </Button>
          <Button
            variant="danger"
            onClick={handleConfirm}
            disabled={isDeleting}
          >
            {isDeleting ? 'Deleting...' : 'Delete'}
          </Button>
        </div>
      </div>
    </div>
  );
}
