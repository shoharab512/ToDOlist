"""TDD tests for Strategy pattern task filtering and sorting (Module 3)."""

from datetime import date

from app.modules.filtering.service import TaskQueryService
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
)


def _sample_tasks() -> list[Task]:
    return [
        Task(
            id=1,
            title="Submit CSE 3206 essay",
            description="Reflection essay 500-700 words",
            priority=Priority.HIGH,
            status=TaskStatus.PENDING,
            category_id=1,
            due_date="2026-12-01",
        ),
        Task(
            id=2,
            title="Buy groceries",
            description="Milk and coffee",
            priority=Priority.LOW,
            status=TaskStatus.COMPLETED,
            category_id=2,
            due_date="2026-12-10",
        ),
        Task(
            id=3,
            title="Write Selenium tests",
            description="Verify task creation flow",
            priority=Priority.MEDIUM,
            status=TaskStatus.PENDING,
            category_id=1,
            due_date="2026-12-05",
        ),
    ]


def test_individual_filter_strategies():
    tasks = _sample_tasks()

    assert [t.id for t in StatusFilterStrategy(TaskStatus.PENDING).filter(tasks)] == [1, 3]
    assert [t.id for t in PriorityFilterStrategy(Priority.HIGH).filter(tasks)] == [1]
    assert [t.id for t in CategoryFilterStrategy(1).filter(tasks)] == [1, 3]
    assert [t.id for t in SearchFilterStrategy("selenium").filter(tasks)] == [3]
    assert [t.id for t in OverdueFilterStrategy(today=date(2026, 12, 2)).filter(tasks)] == [1]


def test_composite_filter_and_sorting_strategies():
    tasks = _sample_tasks()
    composite = CompositeFilterStrategy(
        [StatusFilterStrategy(TaskStatus.PENDING), CategoryFilterStrategy(1)]
    )
    filtered = composite.filter(tasks)
    assert [t.id for t in filtered] == [1, 3]

    by_priority = PrioritySortStrategy(descending=True).sort(tasks)
    assert [t.id for t in by_priority] == [1, 3, 2]

    by_due = DueDateSortStrategy().sort(tasks)
    assert [t.id for t in by_due] == [1, 3, 2]


def test_task_query_service_combines_filter_and_sort():
    service = TaskQueryService()
    result = service.query(
        _sample_tasks(),
        status=TaskStatus.PENDING,
        sort_by="priority",
    )
    assert [t.id for t in result] == [1, 3]
