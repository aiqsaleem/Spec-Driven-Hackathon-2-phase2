# Todo App - Frontend

A modern, responsive task management web application built with Next.js 16+, featuring secure authentication and real-time task management.

## Features

- **User Authentication**: Secure sign-up and sign-in with Better Auth and JWT tokens
- **Task Management**: Create, read, update, delete, and toggle completion status of tasks
- **Responsive Design**: Mobile-first design that works seamlessly across all devices
- **Optimistic UI Updates**: Instant feedback with automatic error recovery
- **Protected Routes**: Automatic redirect for unauthenticated users
- **Session Management**: Persistent sessions with automatic expiration handling

## Tech Stack

- **Framework**: Next.js 16+ with App Router
- **Language**: TypeScript 5.x
- **Styling**: Tailwind CSS (mobile-first approach)
- **Authentication**: Better Auth with JWT
- **Forms**: React Hook Form + Zod validation
- **State Management**: React Context + hooks
- **API Client**: Fetch API with centralized error handling

## Prerequisites

- Node.js 18.x or higher
- npm or yarn package manager
- Backend API running (see backend README)

## Installation

1. **Clone the repository** (if not already done):
   ```bash
   git clone <repository-url>
   cd phase2/frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Configure environment variables**:

   Copy `.env.local.example` to `.env.local`:
   ```bash
   cp .env.local.example .env.local
   ```

   Update the values in `.env.local`:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   BETTER_AUTH_SECRET=your-secret-key-here
   BETTER_AUTH_URL=http://localhost:3000
   ```

   **Important**:
   - `NEXT_PUBLIC_API_URL`: URL of your backend API
   - `BETTER_AUTH_SECRET`: Generate a secure random string (min 32 characters)
   - `BETTER_AUTH_URL`: URL where your frontend is running

4. **Start the development server**:
   ```bash
   npm run dev
   ```

5. **Open your browser**:
   Navigate to [http://localhost:3000](http://localhost:3000)

## Project Structure

```
frontend/
├── src/
│   ├── app/                      # Next.js App Router pages
│   │   ├── (auth)/              # Authentication route group
│   │   │   ├── sign-in/         # Sign-in page
│   │   │   └── sign-up/         # Sign-up page
│   │   ├── (protected)/         # Protected route group
│   │   │   └── dashboard/       # Main dashboard page
│   │   ├── layout.tsx           # Root layout with AuthProvider
│   │   └── page.tsx             # Landing page with redirect logic
│   ├── components/              # React components
│   │   ├── auth/                # Authentication components
│   │   ├── tasks/               # Task management components
│   │   └── ui/                  # Generic UI components
│   ├── lib/                     # Utilities and business logic
│   │   ├── api/                 # API client and methods
│   │   ├── auth/                # Authentication logic
│   │   └── utils/               # Shared utilities
│   ├── types/                   # TypeScript type definitions
│   ├── styles/                  # Global styles
│   └── middleware.ts            # Route protection middleware
├── public/                      # Static assets
├── .env.local.example          # Environment variable template
├── next.config.js              # Next.js configuration
├── tailwind.config.js          # Tailwind CSS configuration
└── tsconfig.json               # TypeScript configuration
```

## Architecture Overview

### Authentication Flow

1. **Sign Up**: User creates account → Backend validates → JWT token returned → Session stored
2. **Sign In**: User authenticates → Backend validates → JWT token returned → Session stored
3. **Protected Routes**: Middleware checks session → Redirects to sign-in if missing
4. **API Requests**: API client automatically attaches JWT token to all requests
5. **Session Expiration**: 401 responses trigger automatic redirect to sign-in

### State Management

- **Authentication State**: React Context (AuthProvider) manages user and session
- **Task State**: Local component state with optimistic UI updates
- **Form State**: React Hook Form manages form state and validation

### API Communication

- **Base Client**: Centralized API client handles JWT injection and error handling
- **Task API**: Specialized methods for task CRUD operations
- **Error Handling**: Consistent error classes (UnauthorizedError, ApiRequestError)
- **Optimistic Updates**: UI updates immediately, reverts on error

### Responsive Design

- **Mobile-First**: Tailwind CSS breakpoints (sm: 640px, md: 768px, lg: 1024px, xl: 1280px)
- **Grid Layout**: 1 column (mobile) → 2 columns (tablet) → 3 columns (desktop)
- **Touch Targets**: Minimum 44x44px for interactive elements
- **Accessibility**: ARIA labels, keyboard navigation, focus indicators

## Available Scripts

- `npm run dev` - Start development server (http://localhost:3000)
- `npm run build` - Build production bundle
- `npm run start` - Start production server
- `npm run lint` - Run ESLint for code quality

## User Stories Implemented

### US1: User Authentication (P1) ✅
- Users can sign up with email and password
- Users can sign in with credentials
- Sessions persist across browser restarts
- Unauthenticated users are redirected to sign-in

### US2: View Tasks Dashboard (P2) ✅
- Users can view all their tasks in a responsive grid
- Tasks are ordered by creation date (newest first)
- Loading states and empty states are handled gracefully

### US3: Create New Tasks (P3) ✅
- Users can create tasks with title and optional description
- Form validation (title: 1-500 chars, description: max 5000 chars)
- Optimistic UI updates with error recovery

### US4: Edit Existing Tasks (P4) ✅
- Users can edit task title and description
- Inline form display with pre-filled data
- Cancel functionality without saving

### US5: Delete Tasks (P5) ✅
- Users can delete tasks with confirmation dialog
- Optimistic UI updates with error recovery

### US6: Toggle Task Completion (P6) ✅
- Users can mark tasks as complete/incomplete
- Visual feedback (strikethrough, checkmark icon)
- Optimistic UI updates with automatic reversion on error

## Troubleshooting

### Common Issues

**Issue**: "Failed to load tasks" error
- **Solution**: Verify backend API is running and `NEXT_PUBLIC_API_URL` is correct

**Issue**: "Session expired" message appears immediately
- **Solution**: Check that `BETTER_AUTH_SECRET` matches between frontend and backend

**Issue**: Sign-in redirects to sign-in page (loop)
- **Solution**: Clear browser localStorage and cookies, then try again

**Issue**: Tasks not displaying
- **Solution**: Check browser console for errors, verify JWT token is being sent

## Browser Support

- Chrome/Edge (latest 2 versions)
- Firefox (latest 2 versions)
- Safari (latest 2 versions)
- Mobile browsers (iOS Safari, Chrome Mobile)

## Security

- JWT tokens stored in localStorage
- All API requests use HTTPS in production
- Input validation on both client and server
- CSRF protection via Better Auth
- XSS protection via React's built-in escaping
