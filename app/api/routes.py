"""REST API router exposing all TaskFlow functional modules."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, HTTPException, Query, Request, Response

from app.api.schemas import (
    AnalyticsOut,
    CategoryCreate,
    CategoryOut,
    NotificationOut,
    TaskCreate,
    TaskOut,
    TaskUpdate,
)
from app.modules.tasks.models import Priority, TaskStatus
from app.patterns.decorator import (
    CSVTaskExporter,
    JSONTaskExporter,
    SummaryHeaderExportDecorator,
    TimestampedExportDecorator,
)

router = APIRouter(prefix="/api")


def _task_to_out(task) -> TaskOut:
    data = asdict(task)
    return TaskOut(**data)


@router.get("/health", tags=["System"], summary="Health check endpoint")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "TaskFlow"}


@router.get("/categories", response_model=list[CategoryOut], tags=["Categories"], summary="List categories")
def list_categories(request: Request):
    return [asdict(c) for c in request.app.state.category_service.list_categories()]


@router.post("/categories", response_model=CategoryOut, status_code=201, tags=["Categories"], summary="Create a category")
def create_category(payload: CategoryCreate, request: Request):
    try:
        cat = request.app.state.category_service.create_category(payload.name, payload.color)
        return asdict(cat)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.delete("/categories/{category_id}", status_code=204, tags=["Categories"], summary="Delete a category")
def delete_category(category_id: int, request: Request):
    if not request.app.state.category_service.delete_category(category_id):
        raise HTTPException(status_code=404, detail="Category not found")
    return Response(status_code=204)


@router.get("/tasks", response_model=list[TaskOut], tags=["Tasks"], summary="List and filter tasks")
def list_tasks(
    request: Request,
    status: TaskStatus | None = Query(None, description="Filter by task status"),
    priority: Priority | None = Query(None, description="Filter by priority"),
    category_id: int | None = Query(None, description="Filter by category ID"),
    search: str | None = Query(None, description="Keyword search across title, description, and tags"),
    overdue_only: bool = Query(False, description="Return only overdue incomplete tasks"),
    sort_by: str | None = Query(None, pattern="^(priority|due_date)$", description="Sort strategy"),
):
    all_tasks = request.app.state.task_service.list_tasks()
    filtered = request.app.state.query_service.query(
        all_tasks,
        status=status,
        priority=priority,
        category_id=category_id,
        search=search,
        overdue_only=overdue_only,
        sort_by=sort_by,
    )
    return [_task_to_out(t) for t in filtered]


@router.post("/tasks", response_model=TaskOut, status_code=201, tags=["Tasks"], summary="Create a task")
def create_task(payload: TaskCreate, request: Request):
    try:
        task = request.app.state.task_service.create_task(
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            task_type=payload.task_type.value,
            due_date=payload.due_date,
            category_id=payload.category_id,
            tags=payload.tags,
            recurrence_days=payload.recurrence_days,
        )
        return _task_to_out(task)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/tasks/{task_id}", response_model=TaskOut, tags=["Tasks"], summary="Update a task")
def update_task(task_id: int, payload: TaskUpdate, request: Request):
    try:
        task = request.app.state.task_service.update_task(
            task_id,
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            due_date=payload.due_date,
            category_id=payload.category_id,
            tags=payload.tags,
        )
        return _task_to_out(task)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/tasks/{task_id}/complete", response_model=TaskOut, tags=["Tasks"], summary="Mark task completed")
def complete_task(task_id: int, request: Request):
    try:
        return _task_to_out(request.app.state.task_service.complete_task(task_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/tasks/{task_id}/reopen", response_model=TaskOut, tags=["Tasks"], summary="Reopen completed task")
def reopen_task(task_id: int, request: Request):
    try:
        return _task_to_out(request.app.state.task_service.reopen_task(task_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/tasks/{task_id}", status_code=204, tags=["Tasks"], summary="Delete a task")
def delete_task(task_id: int, request: Request):
    if not request.app.state.task_service.delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(status_code=204)


@router.get("/notifications", response_model=list[NotificationOut], tags=["Notifications"], summary="List notifications")
def list_notifications(
    request: Request,
    unread_only: bool = Query(False, description="Only return unread notifications"),
):
    items = request.app.state.notification_service.list_notifications(unread_only=unread_only)
    return [asdict(n) for n in items]


@router.post("/notifications/{notification_id}/read", tags=["Notifications"], summary="Mark notification read")
def mark_notification_read(notification_id: int, request: Request) -> dict[str, bool]:
    if not request.app.state.notification_service.mark_as_read(notification_id):
        raise HTTPException(status_code=404, detail="Notification not found")
    return {"ok": True}


@router.get("/analytics", response_model=AnalyticsOut, tags=["Analytics"], summary="Get productivity analytics")
def get_analytics(request: Request):
    tasks = request.app.state.task_service.list_tasks()
    return request.app.state.analytics_service.summarize(tasks)


@router.get("/export", tags=["Analytics"], summary="Export tasks using Decorator pipeline")
def export_tasks(
    request: Request,
    format: str = Query("json", pattern="^(json|csv)$", description="Export format"),
    include_summary: bool = Query(True, description="Wrap export with Analytics summary"),
):
    tasks = request.app.state.task_service.list_tasks()
    exporter = JSONTaskExporter() if format == "json" else CSVTaskExporter()
    exporter = TimestampedExportDecorator(exporter)
    if include_summary:
        exporter = SummaryHeaderExportDecorator(exporter)

    content = exporter.export(tasks)
    media_type = "application/json" if format == "json" else "text/csv"
    return Response(content=content, media_type=media_type)
