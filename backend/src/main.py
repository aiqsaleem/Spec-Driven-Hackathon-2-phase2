from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from src.core.database import create_db_and_tables, get_session
from src.api.auth import router as auth_router
from src.api.tasks import router as tasks_router
from src.api.files import router as files_router
from src.api.chat import router as chat_router
from src.api.notifications import router as notifications_router
from src.core.middleware import LoggingMiddleware
from src.core.notification_service import NotificationService
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import atexit

app = FastAPI(
    title="Todo App API",
    description="Authentication and task management API",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Frontend origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logging middleware
app.add_middleware(LoggingMiddleware)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle all unhandled exceptions with consistent error response"""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Internal server error"}
    )

# Include routers
app.include_router(auth_router)
app.include_router(tasks_router)
app.include_router(files_router)
app.include_router(chat_router)
app.include_router(notifications_router)


# Background notification checker
def check_notifications_job():
    """Background job to check for tasks due soon and create notifications."""
    try:
        # Get a database session
        session = next(get_session())
        try:
            count = NotificationService.check_and_create_notifications(session)
            print(f"[Notification Check] Created {count} new notifications")
        finally:
            session.close()
    except Exception as e:
        print(f"[Notification Check] Error: {str(e)}")


# Initialize scheduler
scheduler = BackgroundScheduler()
scheduler.add_job(
    func=check_notifications_job,
    trigger=IntervalTrigger(minutes=30),  # Run every 30 minutes
    id='notification_checker',
    name='Check for tasks due soon',
    replace_existing=True
)


@app.on_event("startup")
def on_startup():
    """Initialize database and start background scheduler on startup"""
    create_db_and_tables()

    # Start the notification checker
    scheduler.start()
    print("[Scheduler] Notification checker started (runs every 30 minutes)")

    # Run once immediately on startup
    check_notifications_job()


@app.on_event("shutdown")
def on_shutdown():
    """Shutdown background scheduler gracefully"""
    scheduler.shutdown()
    print("[Scheduler] Notification checker stopped")


# Register shutdown handler
atexit.register(lambda: scheduler.shutdown())


@app.get("/")
def read_root():
    """Health check endpoint"""
    return {"status": "ok", "message": "Todo App API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
