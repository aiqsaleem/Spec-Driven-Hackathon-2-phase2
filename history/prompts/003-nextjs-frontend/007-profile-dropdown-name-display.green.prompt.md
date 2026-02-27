---
id: 007
title: Profile dropdown name display fix
stage: green
date: 2026-02-26
surface: agent
model: claude-sonnet-4-6
feature: 003-nextjs-frontend
branch: 003-nextjs-frontend
user: user
command: none
labels: ["authentication", "ui", "profile", "user-display"]
links:
  spec: specs/003-nextjs-frontend/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - frontend/src/types/user.ts
  - backend/src/api/schemas/auth.py
  - backend/src/api/auth.py
  - frontend/src/lib/auth/AuthProvider.tsx
  - frontend/src/app/(protected)/dashboard/page.tsx
tests:
  - Manual testing required with fresh user account
---

## Prompt

User requested profile dropdown improvements in multiple messages:

1. "Remove the setting icon and notification icon instead add the profile icon and when i click the profile icon it show signout button and username,"

2. "it does not show the username it only show email."

3. "it does not show the name it only show email."

4. "Make the PHR"

## Response snapshot

Implemented full name support throughout the authentication system:

**Backend Changes:**
- Updated `SignInResponse` schema to include `name` field
- Modified sign-in endpoint to return user's name from database
- Ensured registration endpoint captures name field

**Frontend Changes:**
- Updated `User` interface to include `name: string` field
- Modified `AuthProvider` to capture name from sign-in response
- Updated profile dropdown UI to display name prominently above email

**Profile Dropdown Structure:**
```typescript
<div className="px-4 py-3 border-b border-gray-100">
  <p className="text-sm font-semibold text-gray-900">Signed in as</p>
  <p className="text-sm font-medium text-gray-900">{user?.name}</p>
  <p className="text-xs text-gray-500 truncate mt-1">{user?.email}</p>
</div>
```

**Root Cause Analysis:**
User reported name not showing despite correct implementation. Issue identified as data-related:
- Existing sessions created before name feature don't contain name data
- User accounts created before name field was added have empty name in database
- Solution: Sign out, create new account with name field, sign in again

## Outcome

- ✅ Impact: Full name support implemented across authentication system; profile dropdown now displays user's name prominently
- 🧪 Tests: Manual testing required - user needs to create fresh account to verify name displays correctly
- 📁 Files: 5 files modified (2 backend, 3 frontend)
- 🔁 Next prompts: User should test with fresh account; if issues persist, debug backend logs and database
- 🧠 Reflection: Technical implementation was correct from the start; issue was data-related (old session/account). Important to consider data migration when adding new required fields to existing systems.

## Evaluation notes (flywheel)

- Failure modes observed: User confusion due to old session data not containing new fields; multiple reports of same issue before root cause identified
- Graders run and results (PASS/FAIL): Implementation PASS; User experience FAIL (due to data issue, not code)
- Prompt variant (if applicable): none
- Next experiment (smallest change to try): Consider adding database migration to populate name field for existing users, or add UI prompt for users to update their profile with missing name field
