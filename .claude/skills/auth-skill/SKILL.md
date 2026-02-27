---
name: auth-skill
description: Implement secure authentication systems including signup, signin, password hashing, JWT tokens, and Better Auth integration.
---

# Auth Skill – Secure Authentication System

## Instructions

1. **Core authentication flows**

- User signup with validation
- User signin with credentials
- Protected routes with auth middleware

2. **Security implementation**

- Password hashing using bcrypt/argon2
- JWT token generation and verification
- Access & refresh token strategy

3. **Auth integrations**

- Better Auth setup and configuration
- Session or token-based authentication
- Role-based access control (RBAC)

## Best Practices:

- Never store plain-text passwords
- Use strong hashing (bcrypt / argon2)
- Keep JWT secrets in environment variables
- Set token expiration and rotation
- Validate inputs to prevent injection attacks
- Follow least-privilege access rules