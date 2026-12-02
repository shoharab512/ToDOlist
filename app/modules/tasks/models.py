"""Domain models for Task management."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


def utc_now_iso() -> str:
    """Return an ISO-8601 UTC timestamp string."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class TaskType(str, Enum):
    STANDARD = "standard"
    URGENT = "urgent"
    RECURRING = "recurring"


@dataclass
class Task:
    """Core Task domain entity."""

    title: str
    description: str = ""
    priority: Priority = Priority.MEDIUM
    status: TaskStatus = TaskStatus.PENDING
    task_type: TaskType = TaskType.STANDARD
    recurrence_days: int | None = None
    due_date: str | None = None
    category_id: int | None = None
    tags: list[str] = field(default_factory=list)
    id: int | None = None
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)
    completed_at: str | None = None

    def mark_completed(self) -> None:
        now = utc_now_iso()
        self.status = TaskStatus.COMPLETED
        self.completed_at = now
        self.updated_at = now

    def reopen(self) -> None:
        self.status = TaskStatus.PENDING
        self.completed_at = None
        self.updated_at = utc_now_iso()
