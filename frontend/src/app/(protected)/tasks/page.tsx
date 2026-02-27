"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import TaskList from "@/components/tasks/TaskList";
import NewTaskForm from "@/components/tasks/NewTaskForm";

export default function TasksPage() {
  const router = useRouter();
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is authenticated
    const token = localStorage.getItem("auth_token");
    if (!token) {
      router.push("/sign-in");
      return;
    }
    setIsAuthenticated(true);
    setLoading(false);
  }, [router]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p>Loading...</p>
      </div>
    );
  }

  if (!isAuthenticated) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">My Tasks</h1>
          <p className="mt-2 text-sm text-gray-600">
            Manage your todo list
          </p>
        </div>

        <div className="mb-8 bg-white p-6 rounded-lg shadow">
          <h2 className="text-lg font-semibold mb-4">Add New Task</h2>
          <NewTaskForm />
        </div>

        <div className="bg-white rounded-lg shadow">
          <TaskList />
        </div>
      </div>
    </div>
  );
}
