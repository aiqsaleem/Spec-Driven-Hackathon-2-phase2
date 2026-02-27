export interface User {
  id: string;              // UUID from backend
  name: string;            // User's full name
  email: string;           // User's email address
  createdAt: string;       // ISO 8601 timestamp
}

export interface Session {
  user: User;              // Current authenticated user
  token: string;           // JWT token
  expiresAt: string;       // ISO 8601 timestamp (24 hours from sign-in)
}
