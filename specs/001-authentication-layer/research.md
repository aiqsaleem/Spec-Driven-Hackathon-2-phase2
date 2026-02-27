# Research: Authentication & Identity Layer

**Feature**: Authentication & Identity Layer
**Date**: 2026-02-16
**Purpose**: Document architecture decisions, technology choices, and best practices for implementing stateless JWT-based authentication

## Research Areas

### 1. Better Auth Integration with Next.js App Router

**Decision**: Use Better Auth with JWT plugin for frontend authentication

**Rationale**:
- Better Auth is designed specifically for Next.js and supports App Router
- Built-in JWT support eliminates need for custom token handling
- Provides secure session management with configurable token expiry
- Supports server-side and client-side authentication checks
- Integrates seamlessly with Next.js middleware for route protection

**Alternatives Considered**:
- NextAuth.js: More mature but heavier, includes features we don't need (OAuth providers)
- Custom JWT implementation: More control but higher security risk and development time
- Clerk: Third-party service with vendor lock-in and additional costs

**Implementation Pattern**:
- Configure Better Auth in `src/lib/auth.ts` with JWT plugin enabled
- Set token expiry to 24 hours (configurable via environment)
- Store tokens in httpOnly cookies for security
- Use Better Auth hooks for client-side authentication state
- Implement middleware for protected routes

### 2. JWT Verification in FastAPI

**Decision**: Use PyJWT library with HS256 algorithm and shared secret

**Rationale**:
- PyJWT is the standard Python library for JWT handling
- HS256 (HMAC-SHA256) is sufficient for symmetric key verification
- Shared secret approach is simpler than asymmetric keys for single backend
- FastAPI dependency injection makes middleware implementation clean
- Supports token expiry validation out of the box

**Alternatives Considered**:
- python-jose: Similar functionality but less actively maintained
- Asymmetric keys (RS256): Overkill for single backend, adds key management complexity
- Custom JWT parsing: Security risk, reinventing the wheel

**Implementation Pattern**:
```python
# Verify JWT signature and expiry
payload = jwt.decode(
    token,
    settings.BETTER_AUTH_SECRET,
    algorithms=["HS256"]
)
# Extract user_id from payload
user_id = payload.get("sub")  # Standard JWT claim for subject
```

**Security Considerations**:
- Always verify signature before trusting claims
- Check token expiry (exp claim)
- Validate issuer (iss claim) if Better Auth includes it
- Handle malformed tokens gracefully with 401 responses

### 3. Secure Token Storage in Next.js

**Decision**: Store JWT tokens in httpOnly cookies

**Rationale**:
- httpOnly cookies prevent XSS attacks (JavaScript cannot access)
- Secure flag ensures transmission only over HTTPS
- SameSite attribute prevents CSRF attacks
- Better Auth handles cookie management automatically
- Tokens persist across browser sessions

**Alternatives Considered**:
- localStorage: Vulnerable to XSS attacks, not recommended for sensitive tokens
- sessionStorage: Doesn't persist across tabs, lost on browser close
- Memory only: Lost on page refresh, poor UX

**Implementation Pattern**:
- Better Auth automatically stores tokens in httpOnly cookies
- Configure cookie settings in Better Auth config:
  - httpOnly: true
  - secure: true (production only)
  - sameSite: 'lax'
  - maxAge: 24 hours

### 4. Password Hashing Strategy

**Decision**: Use bcrypt with salt rounds of 12

**Rationale**:
- bcrypt is industry standard for password hashing
- Adaptive algorithm that can scale with hardware improvements
- Built-in salt generation prevents rainbow table attacks
- 12 rounds provides good balance between security and performance
- Supported by Better Auth and easily verified in FastAPI

**Alternatives Considered**:
- argon2: More modern but less widely supported
- PBKDF2: Older standard, less resistant to GPU attacks
- scrypt: Good but more complex to configure

**Implementation Pattern**:
- Better Auth handles password hashing on registration
- FastAPI verifies hashed passwords on backend if needed
- Never store or transmit plaintext passwords
- Use passlib library in Python for bcrypt compatibility

### 5. Environment Variable Management

**Decision**: Use .env files with separate secrets for frontend and backend

**Rationale**:
- BETTER_AUTH_SECRET must be identical in both services
- .env files are standard practice and supported by both Next.js and FastAPI
- Separate .env files allow different configurations per environment
- .gitignore prevents accidental secret commits
- Environment variables support deployment to cloud platforms

**Implementation Pattern**:

**Frontend (.env.local)**:
```
BETTER_AUTH_SECRET=<shared-secret>
BETTER_AUTH_URL=http://localhost:3000
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Backend (.env)**:
```
BETTER_AUTH_SECRET=<shared-secret>
DATABASE_URL=postgresql://...
```

**Security Considerations**:
- Generate strong random secret (minimum 32 characters)
- Never commit .env files to version control
- Use different secrets for development and production
- Rotate secrets periodically
- Document secret requirements in README

### 6. API Client Architecture

**Decision**: Centralized API client with automatic token attachment

**Rationale**:
- Single source of truth for API communication
- Automatic Authorization header injection
- Centralized error handling for 401 responses
- Easy to add retry logic or token refresh
- Type-safe with TypeScript

**Implementation Pattern**:
```typescript
// src/lib/api-client.ts
async function apiRequest(endpoint: string, options: RequestInit) {
  const token = await getToken(); // From Better Auth

  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers: {
      ...options.headers,
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
  });

  if (response.status === 401) {
    // Redirect to sign-in or refresh token
    redirectToSignIn();
  }

  return response;
}
```

### 7. User Data Isolation Strategy

**Decision**: Enforce user_id filtering at the database query level

**Rationale**:
- Defense in depth: even if authorization check is bypassed, queries are scoped
- SQLModel makes it easy to add user_id filters to all queries
- Prevents accidental cross-user data leakage
- Aligns with principle of least privilege

**Implementation Pattern**:
```python
# Always filter by authenticated user
def get_user_tasks(db: Session, user_id: str):
    return db.query(Task).filter(Task.user_id == user_id).all()

# Verify ownership before updates
def update_task(db: Session, task_id: int, user_id: str, data: dict):
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == user_id  # Critical: verify ownership
    ).first()
    if not task:
        raise HTTPException(status_code=404)
    # Update task...
```

### 8. Token Expiry and Refresh Strategy

**Decision**: 24-hour token expiry with re-authentication (no refresh tokens in this phase)

**Rationale**:
- 24 hours balances security and user experience
- Simpler implementation without refresh token complexity
- Users rarely need to re-authenticate (once per day)
- Reduces attack surface (no refresh token storage)
- Can add refresh tokens in future phase if needed

**Implementation Pattern**:
- Better Auth configured with 24-hour maxAge
- FastAPI validates exp claim in JWT
- Frontend redirects to sign-in on 401 responses
- Optional: Show warning before token expires

**Future Enhancement**:
- Add refresh tokens for longer sessions
- Implement sliding window expiry
- Add "remember me" functionality

## Architecture Decisions Summary

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Frontend Auth | Better Auth with JWT | Next.js native, JWT support, secure defaults |
| JWT Algorithm | HS256 with shared secret | Sufficient for single backend, simpler than asymmetric |
| Token Storage | httpOnly cookies | XSS protection, automatic management |
| Password Hashing | bcrypt (12 rounds) | Industry standard, adaptive algorithm |
| Secret Management | .env files | Standard practice, deployment-friendly |
| API Client | Centralized with auto-auth | DRY principle, consistent error handling |
| Data Isolation | Query-level user_id filtering | Defense in depth, prevents leakage |
| Token Expiry | 24 hours, re-auth | Security/UX balance, simpler implementation |

## Security Checklist

- [x] Secrets stored in environment variables
- [x] Tokens stored in httpOnly cookies
- [x] JWT signature verification required
- [x] Token expiry enforced
- [x] Password hashing with bcrypt
- [x] User data isolation at query level
- [x] HTTPS-only in production
- [x] CORS configured for frontend origin
- [x] Input validation on all endpoints
- [x] Consistent 401 responses for auth failures

## Performance Considerations

- JWT verification is fast (< 1ms per request)
- bcrypt hashing is intentionally slow (100-200ms) for security
- Database queries filtered by user_id use indexed column
- Token stored in cookie reduces payload size
- Stateless design enables horizontal scaling

## Next Steps

1. Create data-model.md with User and Task entities
2. Generate API contracts in contracts/ directory
3. Create quickstart.md with authentication flow
4. Update agent context with new technologies
