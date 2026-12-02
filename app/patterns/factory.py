"""Creational Design Pattern: Factory Method for constructing task variants."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone

from app.modules.tasks.models import Priority, Task, TaskType


class TaskFactory(ABC):
    """Abstract Creator declaring the factory method for Task instances."""

    @abstractmethod
    def create(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.MEDIUM,
        due_date: str | None = None,
        category_id: int | None = None,
        tags: list[str] | None = None,
        recurrence_days: int | None = None,
    ) -> Task:
        raise NotImplementedError


class StandardTaskFactory(TaskFactory):
    """Creates a standard one-off task."""

    def create(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.MEDIUM,
        due_date: str | None = None,
        category_id: int | None = None,
        tags: list[str] | None = None,
        recurrence_days: int | None = None,
    ) -> Task:
        return Task(
            title=title.strip(),
            description=description.strip(),
            priority=priority,
            task_type=TaskType.STANDARD,
            due_date=due_date,
            category_id=category_id,
            tags=list(tags or []),
        )


class UrgentTaskFactory(TaskFactory):
    """Creates a high-priority task with a default 24-hour deadline and 'urgent' tag."""

    def create(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.HIGH,
        due_date: str | None = None,
        category_id: int | None = None,
        tags: list[str] | None = None,
        recurrence_days: int | None = None,
    ) -> Task:
        resolved_due = due_date or (
            datetime.now(timezone.utc) + timedelta(days=1)
        ).date().isoformat()
        resolved_tags = list(tags or [])
        if "urgent" not in resolved_tags:
            resolved_tags.append("urgent")
        return Task(
            title=title.strip(),
            description=description.strip(),
            priority=Priority.HIGH,
            task_type=TaskType.URGENT,
            due_date=resolved_due,
            category_id=category_id,
            tags=resolved_tags,
        )


class RecurringTaskFactory(TaskFactory):
    """Creates a repeating task that schedules its initial due date from recurrence_days."""

    def create(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.MEDIUM,
        due_date: str | None = None,
        category_id: int | None = None,
        tags: list[str] | None = None,
        recurrence_days: int | None = None,
    ) -> Task:
        if recurrence_days is None or recurrence_days <= 0:
            raise ValueError("recurrence_days must be a positive integer for recurring tasks")
        resolved_due = due_date or (
            datetime.now(timezone.utc) + timedelta(days=recurrence_days)
        ).date().isoformat()
        resolved_tags = list(tags or [])
        if "recurring" not in resolved_tags:
            resolved_tags.append("recurring")
        return Task(
            title=title.strip(),
            description=description.strip(),
            priority=priority,
            task_type=TaskType.RECURRING,
            recurrence_days=recurrence_days,
            due_date=resolved_due,
            category_id=category_id,
            tags=resolved_tags,
        )


class TaskFactoryRegistry:
    """Registry mapping task_type identifiers to concrete TaskFactory implementations."""

    _factories: dict[str, TaskFactory] = {
        TaskType.STANDARD.value: StandardTaskFactory(),
        TaskType.URGENT.value: UrgentTaskFactory(),
        TaskType.RECURRING.value: RecurringTaskFactory(),
    }

    @classmethod
    def create_task(cls, task_type: str = "standard", **kwargs) -> Task:
        factory = cls._factories.get(task_type)
        if factory is None:
            raise ValueError(f"Unsupported task_type: {task_type}")
        return factory.create(**kwargs)
