"""FastAPI application entrypoint wiring all TaskFlow modules and OpenAPI docs."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router as api_router
from app.core.database import DEFAULT_DB_PATH, DatabaseManager
from app.modules.analytics.service import AnalyticsService
from app.modules.categories.repository import SQLiteCategoryRepository
from app.modules.categories.service import CategoryService
from app.modules.filtering.service import TaskQueryService
from app.modules.notifications.repository import SQLiteNotificationRepository
from app.modules.notifications.service import NotificationService
from app.modules.tasks.repository import SQLiteTaskRepository
from app.modules.tasks.service import TaskService
from app.patterns.observer import InAppNotificationObserver, TaskEventBus

STATIC_DIR = Path(__file__).resolve().parent / "static"


def create_app(db_path: str | Path = DEFAULT_DB_PATH) -> FastAPI:
    """Application factory creating a configured FastAPI instance."""
    app = FastAPI(
        title="TaskFlow To-Do List API",
        version="1.0.0",
        description=(
            "Modular To-Do List application built for CSE 3206 Software Engineering Sessional. "
            "Features Factory Method, Strategy, Observer, and Decorator design patterns "
            "with SQLite persistence and Swagger/OpenAPI 3.1 documentation."
        ),
        openapi_tags=[
            {"name": "Tasks", "description": "Create, update, complete, and filter tasks"},
            {"name": "Categories", "description": "Organize tasks into colored categories"},
            {"name": "Notifications", "description": "Event-driven task activity & overdue reminders"},
            {"name": "Analytics", "description": "Productivity metrics and decorated JSON/CSV exports"},
            {"name": "System", "description": "Health and service diagnostics"},
        ],
    )

    db = DatabaseManager(db_path)
    db.init_db()

    task_repo = SQLiteTaskRepository(db)
    category_repo = SQLiteCategoryRepository(db)
    notif_repo = SQLiteNotificationRepository(db)

    event_bus = TaskEventBus()
    event_bus.subscribe(InAppNotificationObserver(notif_repo))

    app.state.db = db
    app.state.event_bus = event_bus
    app.state.task_service = TaskService(task_repo, event_bus=event_bus)
    app.state.category_service = CategoryService(category_repo)
    app.state.query_service = TaskQueryService()
    app.state.notification_service = NotificationService(notif_repo, event_bus=event_bus)
    app.state.analytics_service = AnalyticsService()

    app.include_router(api_router)
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    def serve_ui():
        return FileResponse(STATIC_DIR / "index.html")

    return app


app = create_app()
