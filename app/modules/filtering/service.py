"""Query service composing Strategy objects for filtering and sorting tasks."""

from __future__ import annotations

from datetime import date

from app.modules.tasks.models import Priority, Task, TaskStatus
from app.patterns.strategy import (
    CategoryFilterStrategy,
    CompositeFilterStrategy,
    DueDateSortStrategy,
    OverdueFilterStrategy,
    PriorityFilterStrategy,
    PrioritySortStrategy,
    SearchFilterStrategy,
    StatusFilterStrategy,
    TaskFilterStrategy,
    TaskSortStrategy,
)


class TaskQueryService:
    """Builds and executes filter + sort Strategy pipelines."""

    _SORT_STRATEGIES: dict[str, TaskSortStrategy] = {
        "priority": PrioritySortStrategy(descending=True),
        "due_date": DueDateSortStrategy(),
    }

    def query(
        self,
        tasks: list[Task],
        *,
        status: TaskStatus | None = None,
        priority: Priority | None = None,
        category_id: int | None = None,
        search: str | None = None,
        overdue_only: bool = False,
        sort_by: str | None = None,
        today: date | None = None,
    ) -> list[Task]:
        strategies: list[TaskFilterStrategy] = []
        if status is not None:
            strategies.append(StatusFilterStrategy(status))
        if priority is not None:
            strategies.append(PriorityFilterStrategy(priority))
        if category_id is not None:
            strategies.append(CategoryFilterStrategy(category_id))
        if search:
            strategies.append(SearchFilterStrategy(search))
        if overdue_only:
            strategies.append(OverdueFilterStrategy(today=today))

        filtered = CompositeFilterStrategy(strategies).filter(tasks)
        if sort_by:
            sorter = self._SORT_STRATEGIES.get(sort_by)
            if sorter is None:
                raise ValueError(f"Unsupported sort_by strategy: {sort_by}")
            return sorter.sort(filtered)
        return filtered
