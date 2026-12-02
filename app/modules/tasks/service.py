"""Business logic for Task management."""

from __future__ import annotations

from app.modules.tasks.models import Priority, Task, utc_now_iso
from app.modules.tasks.repository import TaskRepository
from app.patterns.factory import TaskFactoryRegistry


class TaskService:
    """Application service coordinating Task CRUD and lifecycle transitions."""

    def __init__(self, repository: TaskRepository) -> None:
        self.repository = repository

    def create_task(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.MEDIUM,
        task_type: str = "standard",
        due_date: str | None = None,
        category_id: int | None = None,
        tags: list[str] | None = None,
        recurrence_days: int | None = None,
    ) -> Task:
        if not title or not title.strip():
            raise ValueError("Title cannot be empty")

        task = TaskFactoryRegistry.create_task(
            task_type=task_type,
            title=title,
            description=description,
            priority=priority,
            due_date=due_date,
            category_id=category_id,
            tags=tags,
            recurrence_days=recurrence_days,
        )
        return self.repository.create(task)

    def get_task(self, task_id: int) -> Task | None:
        return self.repository.get_by_id(task_id)

    def list_tasks(self) -> list[Task]:
        return self.repository.list_all()

    def update_task(
        self,
        task_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
        priority: Priority | None = None,
        due_date: str | None = None,
        category_id: int | None = None,
        tags: list[str] | None = None,
    ) -> Task:
        task = self.repository.get_by_id(task_id)
        if task is None:
            raise KeyError(f"Task {task_id} not found")
        if title is not None:
            if not title.strip():
                raise ValueError("Title cannot be empty")
            task.title = title.strip()
        if description is not None:
            task.description = description.strip()
        if priority is not None:
            task.priority = priority
        if due_date is not None:
            task.due_date = due_date
        if category_id is not None:
            task.category_id = category_id
        if tags is not None:
            task.tags = list(tags)
        task.updated_at = utc_now_iso()
        return self.repository.update(task)

    def complete_task(self, task_id: int) -> Task:
        task = self.repository.get_by_id(task_id)
        if task is None:
            raise KeyError(f"Task {task_id} not found")
        task.mark_completed()
        return self.repository.update(task)

    def reopen_task(self, task_id: int) -> Task:
        task = self.repository.get_by_id(task_id)
        if task is None:
            raise KeyError(f"Task {task_id} not found")
        task.reopen()
        return self.repository.update(task)

    def delete_task(self, task_id: int) -> bool:
        return self.repository.delete(task_id)

    def filter_tasks_naive(self, criterion: str, value: str) -> list[Task]:
        """Naive inline filtering (anti-pattern example for PR review)."""
        tasks = self.repository.list_all()
        if criterion == "status":
            return [t for t in tasks if t.status.value == value]
        elif criterion == "priority":
            return [t for t in tasks if t.priority.value == value]
        elif criterion == "keyword":
            return [t for t in tasks if value.lower() in t.title.lower()]
        return tasks
