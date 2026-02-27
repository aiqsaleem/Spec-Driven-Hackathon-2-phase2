/**
 * API Type Definitions
 *
 * TypeScript types for all API requests and responses.
 * These types match the backend API contracts from feature 002-task-service.
 */

// ============================================================================
// Entity Types
// ============================================================================

export interface User {
  id: string;              // UUID
  email: string;
  createdAt: string;       // ISO 8601 timestamp
}

export interface Task {
  id: string;              // UUID
  userId: string;          // UUID
  title: string;           // 1-500 characters
  description: string | null;  // Optional, max 5000 characters
  completed: boolean;
  createdAt: string;       // ISO 8601 timestamp
  updatedAt: string;       // ISO 8601 timestamp
}

export interface Session {
  user: User;
  token: string;           // JWT token
  expiresAt: string;       // ISO 8601 timestamp
}

// ============================================================================
// Authentication API Types
// ============================================================================

export interface SignUpRequest {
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

// ============================================================================
// Task API Types
// ============================================================================

export interface CreateTaskRequest {
  title: string;           // Required, 1-500 chars
  description?: string;    // Optional, max 5000 chars
}

export type CreateTaskResponse = Task;

export interface UpdateTaskRequest {
  title: string;           // Required, 1-500 chars
  description: string | null;
  completed: boolean;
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

// ============================================================================
// Error Types
// ============================================================================

export interface ApiError {
  error: string;
  statusCode: number;
  details?: string;
}

export class UnauthorizedError extends Error {
  constructor(message: string = 'Unauthorized') {
    super(message);
    this.name = 'UnauthorizedError';
  }
}

export class ApiRequestError extends Error {
  statusCode: number;
  details?: string;

  constructor(statusCode: number, message: string, details?: string) {
    super(message);
    this.name = 'ApiRequestError';
    this.statusCode = statusCode;
    this.details = details;
  }
}

// ============================================================================
// API Client Configuration
// ============================================================================

export interface ApiClientConfig {
  baseURL: string;
  getToken: () => string | null;
  onUnauthorized?: () => void;
}
