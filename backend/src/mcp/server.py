from fastmcp import FastMCP
from contextlib import asynccontextmanager
from src.core.database import engine
import os

# Initialize MCP server
mcp = FastMCP(
    name="TaskManagementServer",
    version="1.0.0",
    description="MCP server for task management operations with user isolation"
)


@asynccontextmanager
async def db_lifespan(server):
    """
    Lifespan context manager for database connection pool.

    Ensures database engine is properly initialized and disposed.
    """
    try:
        yield {"db_engine": engine}
    finally:
        engine.dispose()


# Register lifespan handler
mcp.lifespan(db_lifespan)


# Import and register tools (will be added as we create them)
# Tools will be registered via decorators in their respective modules
from src.mcp.tools import add_task  # noqa: F401
