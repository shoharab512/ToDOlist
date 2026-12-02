"""Pydantic request and response schemas documented in OpenAPI 3.1 / Swagger UI."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.modules.tasks.models import Priority, TaskStatus, TaskType


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=60, examples=["CSE 3206"])
    color: str = Field("#4f46e5", pattern=r"^#[0-9a-fA-F]{6}$", examples=["#4f46e5"])


class CategoryOut(BaseModel):
    id: int
    name: str
    color: str
    created_at: str


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=160, examples=["Write UML class diagram"])
    description: str = Field("", max_length=1000, examples=["Include Factory, Decorator, Strategy, Observer"])
    priority: Priority = Field(Priority.MEDIUM, examples=["high"])
    task_type: TaskType = Field(TaskType.STANDARD, examples=["standard"])
    due_date: str | None = Field(None, examples=["2026-12-05"])
    category_id: int | None = Field(None, examples=[1])
    tags: list[str] = Field(default_factory=list, examples=[["ruet", "sdlc"]])
    recurrence_days: int | None = Field(None, ge=1, examples=[7])


class TaskUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=160)
    description: str | None = Field(None, max_length=1000)
    priority: Priority | None = None
    due_date: str | None = None
    category_id: int | None = None
    tags: list[str] | None = None


class TaskOut(BaseModel):
    id: int
    title: str
    description: str
    priority: Priority
    status: TaskStatus
    task_type: TaskType
    recurrence_days: int | None
    due_date: str | None
    category_id: int | None
    tags: list[str]
    created_at: str
    updated_at: str
    completed_at: str | None


class NotificationOut(BaseModel):
    id: int
    task_id: int | None
    event_type: str
    message: str
    channel: str
    is_read: bool
    created_at: str


class AnalyticsOut(BaseModel):
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    overdue_tasks: int
    completion_rate: float
    by_priority: dict[str, int]
    by_category: dict[str, int]
