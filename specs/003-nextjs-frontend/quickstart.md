# Quickstart Guide: Frontend Web Application (Next.js 16+)

**Feature**: 003-nextjs-frontend | **Date**: 2026-02-17
**Purpose**: Setup instructions and development workflow for the Next.js frontend application.

## Prerequisites

Before starting, ensure you have:

- **Node.js**: Version 18.x or higher
- **npm** or **yarn**: Package manager
- **Backend API**: Feature 002-task-service running and accessible
- **Database**: PostgreSQL database configured for backend
- **Git**: For version control

## Environment Setup

### 1. Install Dependencies

From the repository root:

```bash
cd frontend
npm install
```

Or with yarn:

```bash
cd frontend
yarn install
```

### 2. Configure Environment Variables

Create a `.env.local` file in the `frontend/` directory:

```bash
cp .env.local.example .env.local
```

Edit `.env.local` with your configuration:

```env
# Backend API URL
NEXT_PUBLIC_API_URL=http://localhost:8000

# Better Auth Configuration
BETTER_AUTH_SECRET=your-shared-secret-here
BETTER_AUTH_URL=http://localhost:3000

# Optional: Enable debug logging
NEXT_PUBLIC_DEBUG=false
```

**Important**: The `BETTER_AUTH_SECRET` must match the secret configured in the backend (feature 001).

### 3. Verify Backend Connectivity

Ensure the backend API is running:

```bash
# From backend directory
cd ../backend
python -m uvicorn src.main:app --reload
```

Test backend health:

```bash
curl http://localhost:8000/
# Expected: {"status":"ok","message":"Todo App API is running"}
```

## Development Workflow

### Start Development Server

```bash
cd frontend
npm run dev
```

The application will be available at `http://localhost:3000`.

### Project Structure

```
frontend/
├── src/
│   ├── app/              # Next.js App Router pages
│   ├── components/       # Reusable UI components
│   ├── lib/              # Utilities and API client
│   ├── types/            # TypeScript type definitions
│   └── styles/           # Global styles
├── public/               # Static assets
├── .env.local            # Environment variables (not committed)
└── package.json          # Dependencies
```

### Key Files

- **`src/app/layout.tsx`**: Root layout with auth provider
- **`src/lib/api/client.ts`**: API client with JWT handling
- **`src/lib/auth/better-auth.ts`**: Better Auth configuration
- **`src/components/auth/`**: Authentication components
- **`src/components/tasks/`**: Task management components

## User Journeys

### 1. Sign Up Flow

1. Navigate to `http://localhost:3000/sign-up`
2. Enter email and password (min 8 characters)
3. Submit form
4. Backend creates user account
5. Frontend receives JWT token
6. Redirect to dashboard

**Test Credentials**:
- Email: `test@example.com`
- Password: `password123`

### 2. Sign In Flow

1. Navigate to `http://localhost:3000/sign-in`
2. Enter registered email and password
3. Submit form
4. Backend validates credentials
5. Frontend receives JWT token
6. Redirect to dashboard

### 3. Task Management Flow

**Prerequisites**: User must be signed in

**Create Task**:
1. Navigate to dashboard (`/dashboard`)
2. Click "Create Task" button
3. Enter title (required, 1-500 chars)
4. Optionally enter description (max 5000 chars)
5. Submit form
6. Task appears at top of list

**Edit Task**:
1. Click "Edit" button on a task
2. Modify title, description, or completion status
3. Submit form
4. Changes reflected immediately

**Delete Task**:
1. Click "Delete" button on a task
2. Confirm deletion in dialog
3. Task removed from list

**Toggle Completion**:
1. Click checkbox/toggle on a task
2. Completion status updates immediately
3. Visual indication (strikethrough, checkmark)

## Testing

### Run Unit Tests

```bash
npm run test
```

### Run E2E Tests

```bash
npm run test:e2e
```

### Run Type Checking

```bash
npm run type-check
```

### Run Linting

```bash
npm run lint
```

## API Integration

### Authentication Endpoints

**Sign Up**:
```typescript
POST /auth/register
Body: { email: string, password: string }
Response: { user: User, token: string }
```

**Sign In**:
```typescript
POST /auth/sign-in
Body: { email: string, password: string }
Response: { user: User, token: string }
```

### Task Endpoints

All task endpoints require `Authorization: Bearer <token>` header.

**List Tasks**:
```typescript
GET /api/tasks
Response: Task[]
```

**Create Task**:
```typescript
POST /api/tasks
Body: { title: string, description?: string }
Response: Task
```

**Get Task**:
```typescript
GET /api/tasks/{taskId}
Response: Task
```

**Update Task**:
```typescript
PUT /api/tasks/{taskId}
Body: { title: string, description: string | null, completed: boolean }
Response: Task
```

**Toggle Completion**:
```typescript
PATCH /api/tasks/{taskId}/complete
Body: { completed: boolean }
Response: Task
```

**Delete Task**:
```typescript
DELETE /api/tasks/{taskId}
Response: { message: string }
```

## Troubleshooting

### Issue: "Network error" when calling API

**Solution**:
1. Verify backend is running: `curl http://localhost:8000/`
2. Check `NEXT_PUBLIC_API_URL` in `.env.local`
3. Ensure CORS is configured in backend (should allow `http://localhost:3000`)

### Issue: "Unauthorized" error on protected routes

**Solution**:
1. Verify JWT token is present in cookies (check browser DevTools → Application → Cookies)
2. Check `BETTER_AUTH_SECRET` matches between frontend and backend
3. Ensure token hasn't expired (24-hour expiration)
4. Try signing out and signing in again

### Issue: "Session expired" message appears immediately

**Solution**:
1. Verify `BETTER_AUTH_SECRET` is identical in frontend and backend `.env` files
2. Check backend JWT verification logic in `src/auth/jwt.py`
3. Ensure system clocks are synchronized (JWT expiration is time-based)

### Issue: Tasks not appearing in dashboard

**Solution**:
1. Open browser DevTools → Network tab
2. Check if `GET /api/tasks` request succeeds
3. Verify JWT token is attached to request headers
4. Check backend logs for errors
5. Ensure user_id in JWT matches tasks in database

### Issue: Form validation not working

**Solution**:
1. Check browser console for JavaScript errors
2. Verify Zod schemas are correctly defined
3. Ensure React Hook Form is properly configured
4. Test validation rules match spec requirements (title: 1-500 chars, description: max 5000 chars)

## Development Tips

### Hot Reload

Next.js automatically reloads when you save files. If hot reload stops working:

```bash
# Restart dev server
npm run dev
```

### Debugging

Enable debug logging in `.env.local`:

```env
NEXT_PUBLIC_DEBUG=true
```

Use browser DevTools:
- **Console**: View logs and errors
- **Network**: Inspect API requests/responses
- **Application**: Check cookies and local storage
- **React DevTools**: Inspect component state

### Code Quality

Before committing:

```bash
npm run lint        # Check code style
npm run type-check  # Verify TypeScript types
npm run test        # Run unit tests
```

## Performance Optimization

### Production Build

```bash
npm run build
npm run start
```

### Bundle Analysis

```bash
npm run analyze
```

### Lighthouse Audit

1. Open Chrome DevTools
2. Navigate to "Lighthouse" tab
3. Run audit for Performance, Accessibility, Best Practices, SEO

**Target Scores**:
- Performance: 90+
- Accessibility: 90+
- Best Practices: 90+
- SEO: 90+

## Deployment

### Vercel (Recommended)

1. Push code to GitHub
2. Import repository in Vercel dashboard
3. Configure environment variables:
   - `NEXT_PUBLIC_API_URL`: Production backend URL
   - `BETTER_AUTH_SECRET`: Production secret (must match backend)
   - `BETTER_AUTH_URL`: Production frontend URL
4. Deploy

### Custom Hosting

```bash
# Build production bundle
npm run build

# Start production server
npm run start
```

Ensure environment variables are set in production environment.

## Security Checklist

Before deploying to production:

- [ ] `BETTER_AUTH_SECRET` is strong and unique (min 32 characters)
- [ ] `BETTER_AUTH_SECRET` matches between frontend and backend
- [ ] Environment variables are not committed to Git
- [ ] HTTPS is enabled for production
- [ ] CORS is configured to allow only production frontend origin
- [ ] JWT tokens are stored in httpOnly cookies
- [ ] API client handles 401 errors and triggers re-authentication
- [ ] Input validation is enabled on all forms
- [ ] Error messages don't expose sensitive information

## Next Steps

After completing setup:

1. **Run `/sp.tasks`**: Generate implementation tasks from this plan
2. **Run `/sp.implement`**: Execute tasks to build the application
3. **Test User Journeys**: Verify all acceptance scenarios from spec.md
4. **Run `/sp.git.commit_pr`**: Commit changes and create pull request

## Support

For issues or questions:

1. Check this quickstart guide
2. Review spec.md for requirements
3. Review plan.md for architecture decisions
4. Check backend README.md for API documentation
5. Review PHR history in `history/prompts/003-nextjs-frontend/`

## References

- [Next.js 16 Documentation](https://nextjs.org/docs)
- [Better Auth Documentation](https://better-auth.com/docs)
- [React Hook Form Documentation](https://react-hook-form.com/)
- [Tailwind CSS Documentation](https://tailwindcss.com/docs)
- [TypeScript Documentation](https://www.typescriptlang.org/docs/)
