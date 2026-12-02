"""Behavioral Design Pattern: Strategy for task filtering and sorting."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from app.modules.tasks.models import Priority, Task, TaskStatus

_PRIORITY_RANK = {Priority.LOW: 1, Priority.MEDIUM: 2, Priority.HIGH: 3}


class TaskFilterStrategy(ABC):
    """Abstract strategy defining a task filtering predicate."""

    @abstractmethod
    def filter(self, tasks: list[Task]) -> list[Task]:
        raise NotImplementedError


class StatusFilterStrategy(TaskFilterStrategy):
    def __init__(self, status: TaskStatus) -> None:
        self.status = status

    def filter(self, tasks: list[Task]) -> list[Task]:
        return [t for t in tasks if t.status == self.status]


class PriorityFilterStrategy(TaskFilterStrategy):
    def __init__(self, priority: Priority) -> None:
        self.priority = priority

    def filter(self, tasks: list[Task]) -> list[Task]:
        return [t for t in tasks if t.priority == self.priority]


class CategoryFilterStrategy(TaskFilterStrategy):
    def __init__(self, category_id: int) -> None:
        self.category_id = category_id

    def filter(self, tasks: list[Task]) -> list[Task]:
        return [t for t in tasks if t.category_id == self.category_id]


class SearchFilterStrategy(TaskFilterStrategy):
    def __init__(self, keyword: str) -> None:
        self.keyword = keyword.strip().lower()

    def filter(self, tasks: list[Task]) -> list[Task]:
        if not self.keyword:
            return tasks
        return [
            t
            for t in tasks
            if self.keyword in t.title.lower()
            or self.keyword in t.description.lower()
            or any(self.keyword in tag.lower() for tag in t.tags)
        ]


class OverdueFilterStrategy(TaskFilterStrategy):
    """Selects non-completed tasks whose due_date is strictly before `today`."""

    def __init__(self, today: date | None = None) -> None:
        self.today = today or date.today()

    def filter(self, tasks: list[Task]) -> list[Task]:
        cutoff = self.today.isoformat()
        return [
            t
            for t in tasks
            if t.status != TaskStatus.COMPLETED and t.due_date is not None and t.due_date < cutoff
        ]


class CompositeFilterStrategy(TaskFilterStrategy):
    """Applies multiple TaskFilterStrategy instances sequentially (logical AND)."""

    def __init__(self, strategies: list[TaskFilterStrategy]) -> None:
        self.strategies = strategies

    def filter(self, tasks: list[Task]) -> list[Task]:
        result = tasks
        for strategy in self.strategies:
            result = strategy.filter(result)
        return result


class TaskSortStrategy(ABC):
    """Abstract strategy for ordering a list of tasks."""

    @abstractmethod
    def sort(self, tasks: list[Task]) -> list[Task]:
        raise NotImplementedError


class PrioritySortStrategy(TaskSortStrategy):
    def __init__(self, descending: bool = True) -> None:
        self.descending = descending

    def sort(self, tasks: list[Task]) -> list[Task]:
        return sorted(
            tasks,
            key=lambda t: _PRIORITY_RANK[t.priority],
            reverse=self.descending,
        )


class DueDateSortStrategy(TaskSortStrategy):
    def sort(self, tasks: list[Task]) -> list[Task]:
        return sorted(tasks, key=lambda t: (t.due_date is None, t.due_date or ""))
