import { User } from './user';
import { Task } from './task';

// Authentication API Types
export interface SignUpRequest {
  name: string;
  email: string;
  password: string;        // Min 8 characters
}

export interface SignUpResponse {
  user: User;
  token: string;
}

export interface SignInRequest {
  email: string;
  password: string;
}

export interface SignInResponse {
  user: User;
  token: string;
}

// Task API Types
export interface CreateTaskRequest {
  title: string;           // Required, 1-500 chars
  description?: string;    // Optional, max 5000 chars
  category?: 'work' | 'personal' | 'health' | 'learning';  // Optional, defaults to 'personal'
  priority?: 'high' | 'medium' | 'low';  // Optional, defaults to 'medium'
  due_date?: string;       // Optional, ISO 8601 datetime
}

export type CreateTaskResponse = Task;

export interface UpdateTaskRequest {
  title: string;           // Required, 1-500 chars
  description: string | null;
  completed: boolean;
  category: 'work' | 'personal' | 'health' | 'learning';
  priority: 'high' | 'medium' | 'low';
  due_date?: string | null; // Optional, ISO 8601 datetime
}

export type UpdateTaskResponse = Task;

export interface ToggleCompletionRequest {
  completed: boolean;
}

export type ToggleCompletionResponse = Task;

export interface DeleteTaskResponse {
  message: string;
}

export type ListTasksResponse = Task[];

// Error Types
export interface ApiError {
  error: string;
  statusCode: number;
  details?: string;
}

// API Client Configuration
export interface ApiClientConfig {
  baseURL: string;
  getToken: () => string | null;
  onUnauthorized?: () => void;
}
