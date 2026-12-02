"""Business logic for Task management."""

from __future__ import annotations

from typing import TYPE_CHECKING

from app.modules.tasks.models import Priority, Task, utc_now_iso
from app.modules.tasks.repository import TaskRepository
from app.patterns.factory import TaskFactoryRegistry

if TYPE_CHECKING:
    from app.patterns.observer import TaskEventBus


class TaskService:
    """Application service coordinating Task CRUD and lifecycle transitions."""

    def __init__(
        self,
        repository: TaskRepository,
        event_bus: TaskEventBus | None = None,
    ) -> None:
        self.repository = repository
        self.event_bus = event_bus

    def _emit(self, event_type: str, task: Task) -> None:
        if self.event_bus is not None:
            from app.patterns.observer import TaskEvent

            self.event_bus.publish(TaskEvent(event_type=event_type, task=task))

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
        created = self.repository.create(task)
        self._emit("task_created", created)
        return created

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
        updated = self.repository.update(task)
        self._emit("task_completed", updated)
        return updated

    def reopen_task(self, task_id: int) -> Task:
        task = self.repository.get_by_id(task_id)
        if task is None:
            raise KeyError(f"Task {task_id} not found")
        task.reopen()
        updated = self.repository.update(task)
        self._emit("task_reopened", updated)
        return updated

    def delete_task(self, task_id: int) -> bool:
        return self.repository.delete(task_id)

    def get_status_counts(self) -> dict[str, int]:
        """Return counts grouped by task status for analytics dashboards."""
        tasks = self.repository.list_all()
        completed = sum(1 for t in tasks if t.completed_at is not None)
        return {"total": len(tasks), "completed": completed, "pending": len(tasks) - completed}
