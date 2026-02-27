/**
 * API Client Interface
 *
 * Centralized API client for all backend communication.
 * Automatically handles JWT token injection, error handling, and type safety.
 */

import {
  ApiClientConfig,
  ApiRequestError,
  UnauthorizedError,
  // Auth types
  SignUpRequest,
  SignUpResponse,
  SignInRequest,
  SignInResponse,
  // Task types
  CreateTaskRequest,
  CreateTaskResponse,
  UpdateTaskRequest,
  UpdateTaskResponse,
  ToggleCompletionRequest,
  ToggleCompletionResponse,
  DeleteTaskResponse,
  ListTasksResponse,
} from './types';

/**
 * Base API Client
 *
 * Handles HTTP requests with automatic JWT token injection and error handling.
 */
export class ApiClient {
  private baseURL: string;
  private getToken: () => string | null;
  private onUnauthorized?: () => void;

  constructor(config: ApiClientConfig) {
    this.baseURL = config.baseURL;
    this.getToken = config.getToken;
    this.onUnauthorized = config.onUnauthorized;
  }

  /**
   * Make an authenticated API request
   */
  private async request<T>(
    endpoint: string,
    options?: RequestInit
  ): Promise<T> {
    const token = this.getToken();
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options?.headers,
    };

    // Add Authorization header if token exists
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    try {
      const response = await fetch(`${this.baseURL}${endpoint}`, {
        ...options,
        headers,
      });

      // Handle 401 Unauthorized - trigger re-authentication
      if (response.status === 401) {
        if (this.onUnauthorized) {
          this.onUnauthorized();
        }
        throw new UnauthorizedError('Session expired. Please sign in again.');
      }

      // Handle other error responses
      if (!response.ok) {
        const errorText = await response.text();
        let errorMessage = 'An error occurred';
        let errorDetails: string | undefined;

        try {
          const errorJson = JSON.parse(errorText);
          errorMessage = errorJson.error || errorMessage;
          errorDetails = errorJson.details;
        } catch {
          errorMessage = errorText || errorMessage;
        }

        throw new ApiRequestError(response.status, errorMessage, errorDetails);
      }

      // Handle 204 No Content
      if (response.status === 204) {
        return {} as T;
      }

      // Parse JSON response
      return await response.json();
    } catch (error) {
      // Re-throw API errors
      if (error instanceof UnauthorizedError || error instanceof ApiRequestError) {
        throw error;
      }

      // Handle network errors
      throw new ApiRequestError(
        0,
        'Network error. Please check your connection.',
        error instanceof Error ? error.message : undefined
      );
    }
  }

  // ==========================================================================
  // Authentication Methods
  // ==========================================================================

  /**
   * Sign up a new user
   * POST /auth/register
   */
  async signUp(data: SignUpRequest): Promise<SignUpResponse> {
    return this.request<SignUpResponse>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  /**
   * Sign in an existing user
   * POST /auth/sign-in
   */
  async signIn(data: SignInRequest): Promise<SignInResponse> {
    return this.request<SignInResponse>('/auth/sign-in', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // ==========================================================================
  // Task Methods
  // ==========================================================================

  /**
   * Get all tasks for the authenticated user
   * GET /api/tasks
   */
  async getTasks(): Promise<ListTasksResponse> {
    return this.request<ListTasksResponse>('/api/tasks', {
      method: 'GET',
    });
  }

  /**
   * Get a single task by ID
   * GET /api/tasks/{taskId}
   */
  async getTask(taskId: string): Promise<CreateTaskResponse> {
    return this.request<CreateTaskResponse>(`/api/tasks/${taskId}`, {
      method: 'GET',
    });
  }

  /**
   * Create a new task
   * POST /api/tasks
   */
  async createTask(data: CreateTaskRequest): Promise<CreateTaskResponse> {
    return this.request<CreateTaskResponse>('/api/tasks', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  /**
   * Update an existing task
   * PUT /api/tasks/{taskId}
   */
  async updateTask(
    taskId: string,
    data: UpdateTaskRequest
  ): Promise<UpdateTaskResponse> {
    return this.request<UpdateTaskResponse>(`/api/tasks/${taskId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  /**
   * Toggle task completion status
   * PATCH /api/tasks/{taskId}/complete
   */
  async toggleTaskCompletion(
    taskId: string,
    data: ToggleCompletionRequest
  ): Promise<ToggleCompletionResponse> {
    return this.request<ToggleCompletionResponse>(
      `/api/tasks/${taskId}/complete`,
      {
        method: 'PATCH',
        body: JSON.stringify(data),
      }
    );
  }

  /**
   * Delete a task
   * DELETE /api/tasks/{taskId}
   */
  async deleteTask(taskId: string): Promise<DeleteTaskResponse> {
    return this.request<DeleteTaskResponse>(`/api/tasks/${taskId}`, {
      method: 'DELETE',
    });
  }
}

/**
 * Create an API client instance
 *
 * Usage:
 * ```typescript
 * const apiClient = createApiClient({
 *   baseURL: process.env.NEXT_PUBLIC_API_URL!,
 *   getToken: () => getSessionToken(),
 *   onUnauthorized: () => router.push('/sign-in'),
 * });
 * ```
 */
export function createApiClient(config: ApiClientConfig): ApiClient {
  return new ApiClient(config);
}
