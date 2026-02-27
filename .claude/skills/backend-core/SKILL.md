---
name: backend-core
description: Generate backend routes, handle HTTP requests/responses, and connect to databases. Use for API and server-side development.
---

# Backend Core Development

## Instructions

1. **Route generation**
   - Define RESTful routes (GET, POST, PUT, DELETE)
   - Use clear and consistent URL naming
   - Group routes by feature/module

2. **Request & response handling**
   - Validate incoming request data
   - Handle query params, route params, and request bodies
   - Return proper HTTP status codes
   - Send structured JSON responses

3. **Database connection**
   - Configure database connection (SQL or NoSQL)
   - Use environment variables for credentials
   - Implement basic CRUD operations
   - Handle connection and query errors gracefully

## Best Practices
- Follow REST API standards
- Separate routes, controllers, and services
- Use async/await with proper error handling
- Never expose sensitive data in responses
- Keep database logic out of route files
