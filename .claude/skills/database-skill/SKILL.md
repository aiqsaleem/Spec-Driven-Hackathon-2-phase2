---
name: database-schema
description: Design and manage databases with proper schema, tables, and migrations. Use for backend application development.
---

# Database Schema Design

## Instructions

1. **Schema design**
    - Identify entities and relationships
    - Normalize tables (avoid redundancy)
    - Define primary and foreign keys

2. **Table creation**

    - Use appropriate data types
    - Apply constraints (NOT NULL, UNIQUE)
    - Add indexes for performance

3. **Migrations**

    - Create versioned migration files
    - Support up and down migrations
    - Ensure backward compatibility

## Best Practices:

- Follow naming conventions (snake_case or camelCase consistently)
- Keep tables focused on a single responsibility
- Avoid premature optimization
- Document schema changes clearly
- Use migrations instead of manual DB edits