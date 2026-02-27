# Research: Frontend Web Application (Next.js 16+)

**Feature**: 003-nextjs-frontend | **Date**: 2026-02-17
**Purpose**: Document technology decisions, best practices, and architectural patterns for the Next.js frontend implementation.

## Research Areas

### 1. Next.js 16+ App Router Architecture

**Decision**: Use Next.js App Router with route groups for authentication and protected routes

**Rationale**:
- App Router is the recommended approach for Next.js 16+ (Pages Router is legacy)
- Route groups `(auth)` and `(protected)` provide clean URL structure without affecting paths
- Server Components by default improve performance and reduce client bundle size
- Built-in loading.tsx and error.tsx conventions simplify state management
- Middleware support for authentication checks at the edge

**Alternatives Considered**:
- **Pages Router**: Rejected - legacy approach, lacks Server Components, more complex data fetching
- **Flat route structure**: Rejected - harder to manage authentication boundaries, no logical grouping

**Best Practices**:
- Use Server Components for static content and data fetching
- Mark components with 'use client' only when needed (forms, interactive elements)
- Leverage parallel routes for loading states
- Use middleware for authentication checks before page render
- Implement proper error boundaries with error.tsx files

**References**:
- Next.js 16 App Router documentation
- React Server Components patterns
- Next.js authentication patterns

---

### 2. Better Auth Integration with JWT

**Decision**: Use Better Auth library for authentication with JWT token management

**Rationale**:
- Better Auth provides Next.js-specific integration with App Router support
- Handles JWT token generation, validation, and refresh automatically
- Compatible with existing FastAPI backend JWT verification (shared BETTER_AUTH_SECRET)
- Provides built-in session management with secure storage
- Reduces custom authentication code and potential security vulnerabilities

**Alternatives Considered**:
- **NextAuth.js**: Rejected - more complex setup, primarily designed for OAuth providers
- **Custom JWT implementation**: Rejected - higher security risk, more maintenance overhead
- **Auth0/Clerk**: Rejected - third-party dependency, additional cost, overkill for requirements

**Implementation Approach**:
- Configure Better Auth with email/password provider
- Store JWT tokens in httpOnly cookies for security
- Implement token refresh logic before expiration
- Create auth context provider for session state
- Use middleware to protect routes and redirect unauthenticated users

**Integration Points**:
- Backend expects JWT in `Authorization: Bearer <token>` header
- Token must contain user_id claim for backend user identification
- 24-hour token expiration (configurable via environment variable)
- Sign-up creates user in backend database via POST /auth/register
- Sign-in validates credentials via POST /auth/sign-in

**Security Considerations**:
- BETTER_AUTH_SECRET must match between frontend and backend
- Tokens stored in httpOnly cookies (not localStorage) to prevent XSS
- HTTPS required in production for secure cookie transmission
- Implement CSRF protection for state-changing operations
- Clear tokens on sign-out and session expiration

---

### 3. API Client Architecture

**Decision**: Centralized API client with automatic JWT injection and error handling

**Rationale**:
- Single source of truth for API communication reduces duplication
- Automatic JWT token attachment ensures all requests are authenticated
- Centralized error handling provides consistent user experience
- Type-safe request/response contracts prevent runtime errors
- Easier to add interceptors for logging, retry logic, or request transformation

**Architecture**:

```typescript
// lib/api/client.ts
class ApiClient {
  private baseURL: string;
  private getToken: () => string | null;

  constructor(baseURL: string, getToken: () => string | null) {
    this.baseURL = baseURL;
    this.getToken = getToken;
  }

  async request<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const token = this.getToken();
    const headers = {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
      ...options?.headers,
    };

    const response = await fetch(`${this.baseURL}${endpoint}`, {
      ...options,
      headers,
    });

    if (response.status === 401) {
      // Trigger re-authentication
      throw new UnauthorizedError('Session expired');
    }

    if (!response.ok) {
      throw new ApiError(response.status, await response.text());
    }

    return response.json();
  }
}
```

**Alternatives Considered**:
- **Axios**: Rejected - additional dependency, fetch API is native and sufficient
- **React Query**: Considered for later - adds caching and state management, may be overkill initially
- **SWR**: Considered for later - similar to React Query, evaluate if needed for optimization

**Error Handling Strategy**:
- 401 Unauthorized → Trigger re-authentication flow
- 403 Forbidden → Show "Access denied" message (shouldn't occur with proper user_id filtering)
- 404 Not Found → Show "Resource not found" message
- 400 Bad Request → Show validation errors from response
- 500 Server Error → Show generic "Something went wrong" message with retry option
- Network errors → Show "Connection failed" message with retry option

**Type Safety**:
- Define TypeScript interfaces for all API request/response types
- Use generics in API client methods for type inference
- Validate response shapes at runtime (consider zod for schema validation)

---

### 4. Responsive Design Strategy

**Decision**: Mobile-first approach with Tailwind CSS utility classes

**Rationale**:
- Mobile-first ensures core functionality works on smallest screens
- Tailwind CSS provides responsive utilities (sm:, md:, lg:, xl:) for breakpoint-based styling
- Utility-first approach reduces CSS bundle size and naming conflicts
- Built-in design system ensures consistency
- Faster development with pre-built components

**Breakpoints**:
- **Base (320px+)**: Mobile phones - single column layout, stacked elements
- **sm (640px+)**: Large phones - slightly wider spacing
- **md (768px+)**: Tablets - two-column layouts where appropriate
- **lg (1024px+)**: Desktop - multi-column layouts, sidebar navigation
- **xl (1280px+)**: Large desktop - optimized spacing and typography

**Alternatives Considered**:
- **CSS Modules**: Rejected - more verbose, harder to maintain responsive styles
- **Styled Components**: Rejected - runtime CSS-in-JS has performance overhead
- **Plain CSS**: Rejected - no design system, harder to maintain consistency

**Layout Patterns**:
- Dashboard: Grid layout for task cards (1 column mobile, 2 columns tablet, 3+ columns desktop)
- Forms: Full-width on mobile, max-width container on desktop
- Navigation: Hamburger menu on mobile, horizontal nav on desktop
- Modals: Full-screen on mobile, centered overlay on desktop

**Accessibility Considerations**:
- Minimum 44x44px touch targets on mobile (FR-038)
- Sufficient color contrast (WCAG AA minimum)
- Keyboard navigation support for all interactive elements
- Focus indicators visible for keyboard users
- Semantic HTML (button, nav, main, article)
- ARIA labels for icon-only buttons

---

### 5. State Management Strategy

**Decision**: React hooks and Context API for lightweight state management

**Rationale**:
- Requirements don't justify complex state management (Redux, MobX)
- React Context sufficient for auth state and user session
- Component-local state (useState) for form inputs and UI state
- Server state managed by API client with optimistic updates
- Keeps bundle size small and reduces complexity

**State Categories**:

1. **Authentication State** (Context API):
   - Current user session
   - JWT token
   - Loading/error states
   - Shared across entire app

2. **Server State** (API client + local state):
   - Task list from backend
   - Optimistic updates for mutations
   - Loading/error states per operation
   - Refetch after mutations

3. **UI State** (Component-local useState):
   - Form inputs
   - Modal open/closed
   - Loading spinners
   - Error messages

4. **URL State** (Next.js routing):
   - Current page/route
   - Query parameters (if needed for filtering)

**Alternatives Considered**:
- **Redux Toolkit**: Rejected - overkill for simple CRUD operations, adds complexity
- **Zustand**: Rejected - not needed for current requirements, can add later if needed
- **React Query/SWR**: Deferred - evaluate after initial implementation if caching/refetching becomes complex

**Optimistic UI Pattern**:
```typescript
// Example: Toggle task completion
const toggleTask = async (taskId: string, completed: boolean) => {
  // 1. Optimistically update UI
  setTasks(tasks.map(t => t.id === taskId ? { ...t, completed } : t));

  try {
    // 2. Send API request
    await apiClient.patchTaskCompletion(taskId, completed);
  } catch (error) {
    // 3. Revert on error
    setTasks(tasks.map(t => t.id === taskId ? { ...t, completed: !completed } : t));
    showError('Failed to update task');
  }
};
```

---

### 6. Form Validation Strategy

**Decision**: Client-side validation with React Hook Form and Zod schema validation

**Rationale**:
- React Hook Form provides performant form state management
- Zod enables type-safe schema validation with TypeScript inference
- Client-side validation provides immediate feedback (better UX)
- Schema reusable across forms and API client
- Reduces unnecessary API calls for invalid data

**Validation Rules** (from spec FR-015 to FR-017):
- Task title: Required, 1-500 characters
- Task description: Optional, max 5000 characters
- Email: Required, valid email format
- Password: Required, min 8 characters (backend enforces)

**Alternatives Considered**:
- **Formik**: Rejected - heavier bundle size, React Hook Form is more performant
- **Manual validation**: Rejected - error-prone, harder to maintain
- **Yup**: Rejected - Zod provides better TypeScript integration

**Implementation Pattern**:
```typescript
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const taskSchema = z.object({
  title: z.string().min(1).max(500),
  description: z.string().max(5000).optional(),
});

type TaskFormData = z.infer<typeof taskSchema>;

const TaskForm = () => {
  const { register, handleSubmit, formState: { errors } } = useForm<TaskFormData>({
    resolver: zodResolver(taskSchema),
  });

  const onSubmit = async (data: TaskFormData) => {
    await apiClient.createTask(data);
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <input {...register('title')} />
      {errors.title && <span>{errors.title.message}</span>}
      {/* ... */}
    </form>
  );
};
```

---

### 7. Testing Strategy

**Decision**: Jest + React Testing Library for unit/component tests, Playwright for E2E tests

**Rationale**:
- React Testing Library encourages testing user behavior over implementation details
- Jest provides fast unit test execution with good TypeScript support
- Playwright enables cross-browser E2E testing with reliable selectors
- Aligns with Next.js testing best practices

**Test Coverage Goals**:
- Unit tests: API client, utility functions, validation schemas
- Component tests: Forms, task list, authentication flows
- Integration tests: API client with mocked fetch
- E2E tests: Critical user journeys (sign-up, sign-in, create task, edit task, delete task)

**Alternatives Considered**:
- **Cypress**: Rejected - Playwright has better TypeScript support and faster execution
- **Vitest**: Considered - faster than Jest but less mature ecosystem
- **Enzyme**: Rejected - deprecated, React Testing Library is recommended

---

## Technology Stack Summary

| Category | Technology | Version | Justification |
|----------|-----------|---------|---------------|
| Framework | Next.js | 16+ | App Router, Server Components, required by spec |
| Language | TypeScript | 5.x | Type safety, better DX, catches errors at compile time |
| UI Library | React | 18+ | Included with Next.js, industry standard |
| Styling | Tailwind CSS | 3.x | Utility-first, responsive utilities, small bundle |
| Authentication | Better Auth | Latest | Next.js integration, JWT support, secure by default |
| Forms | React Hook Form | 7.x | Performant, minimal re-renders, good DX |
| Validation | Zod | 3.x | Type-safe schemas, TypeScript inference |
| HTTP Client | Fetch API | Native | No additional dependency, sufficient for requirements |
| Testing (Unit) | Jest + RTL | Latest | Standard for React, good TypeScript support |
| Testing (E2E) | Playwright | Latest | Cross-browser, reliable, fast |

---

## Implementation Priorities

Based on user stories (P1-P6) and technical dependencies:

1. **Phase 1 - Foundation** (P1):
   - Project setup (Next.js, TypeScript, Tailwind)
   - Better Auth configuration
   - API client implementation
   - Authentication pages (sign-up, sign-in)
   - Protected route middleware

2. **Phase 2 - Core Features** (P2-P3):
   - Dashboard layout
   - Task list component with loading/empty states
   - Task creation form with validation
   - API integration for task CRUD

3. **Phase 3 - Enhanced Features** (P4-P6):
   - Task editing functionality
   - Task deletion with confirmation
   - Task completion toggle
   - Optimistic UI updates

4. **Phase 4 - Polish**:
   - Responsive design refinement
   - Error handling improvements
   - Accessibility audit
   - Performance optimization

---

## Risk Mitigation

| Risk | Mitigation Strategy |
|------|---------------------|
| Better Auth compatibility issues | Research Better Auth Next.js 16 examples, have fallback to custom JWT implementation |
| Token refresh complexity | Implement token refresh interceptor early, test expiration scenarios |
| Responsive design inconsistencies | Use Tailwind responsive utilities consistently, test on real devices |
| API client error handling edge cases | Comprehensive error handling tests, document all error scenarios |
| State management complexity | Start simple with Context API, refactor to React Query if needed |
| Form validation performance | Use React Hook Form's uncontrolled mode, debounce validation |

---

## Open Questions

None - all technical decisions resolved based on specification requirements and best practices.

---

## Next Steps

1. Create data-model.md with entity definitions and relationships
2. Generate API contracts in contracts/ directory
3. Create quickstart.md with setup instructions
4. Update agent context with technology stack
5. Proceed to Phase 2 task generation via `/sp.tasks`
