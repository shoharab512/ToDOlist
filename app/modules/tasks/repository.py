"""Task repository interface and SQLite implementation."""

from __future__ import annotations

import json
import sqlite3
from abc import ABC, abstractmethod

from app.core.database import DatabaseManager
from app.modules.tasks.models import Priority, Task, TaskStatus, TaskType


class TaskRepository(ABC):
    """Abstract persistence contract for tasks (enables dependency injection & mocking)."""

    @abstractmethod
    def create(self, task: Task) -> Task:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, task_id: int) -> Task | None:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> list[Task]:
        raise NotImplementedError

    @abstractmethod
    def update(self, task: Task) -> Task:
        raise NotImplementedError

    @abstractmethod
    def delete(self, task_id: int) -> bool:
        raise NotImplementedError


class SQLiteTaskRepository(TaskRepository):
    """SQLite-backed task persistence."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    @staticmethod
    def _row_to_task(row: sqlite3.Row) -> Task:
        return Task(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            priority=Priority(row["priority"]),
            status=TaskStatus(row["status"]),
            task_type=TaskType(row["task_type"]),
            recurrence_days=row["recurrence_days"],
            due_date=row["due_date"],
            category_id=row["category_id"],
            tags=json.loads(row["tags"] or "[]"),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            completed_at=row["completed_at"],
        )

    def create(self, task: Task) -> Task:
        with self.db.connection() as conn:
            cur = conn.execute(
                """
                INSERT INTO tasks (
                    title, description, priority, status, task_type,
                    recurrence_days, due_date, category_id, tags,
                    created_at, updated_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    task.title,
                    task.description,
                    task.priority.value,
                    task.status.value,
                    task.task_type.value,
                    task.recurrence_days,
                    task.due_date,
                    task.category_id,
                    json.dumps(task.tags),
                    task.created_at,
                    task.updated_at,
                    task.completed_at,
                ),
            )
            task.id = cur.lastrowid
        return task

    def get_by_id(self, task_id: int) -> Task | None:
        with self.db.connection() as conn:
            row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return self._row_to_task(row) if row else None

    def list_all(self) -> list[Task]:
        with self.db.connection() as conn:
            rows = conn.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
        return [self._row_to_task(r) for r in rows]

    def update(self, task: Task) -> Task:
        if task.id is None:
            raise ValueError("Cannot update a task without an ID")
        with self.db.connection() as conn:
            conn.execute(
                """
                UPDATE tasks SET
                    title = ?, description = ?, priority = ?, status = ?,
                    task_type = ?, recurrence_days = ?, due_date = ?,
                    category_id = ?, tags = ?, updated_at = ?, completed_at = ?
                WHERE id = ?
                """,
                (
                    task.title,
                    task.description,
                    task.priority.value,
                    task.status.value,
                    task.task_type.value,
                    task.recurrence_days,
                    task.due_date,
                    task.category_id,
                    json.dumps(task.tags),
                    task.updated_at,
                    task.completed_at,
                    task.id,
                ),
            )
        return task

    def delete(self, task_id: int) -> bool:
        with self.db.connection() as conn:
            cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return cur.rowcount > 0
