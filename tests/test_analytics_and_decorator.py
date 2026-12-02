"""TDD tests for Module 5: AnalyticsService and Structural Decorator exporters."""

import json
from datetime import date

from app.modules.analytics.service import AnalyticsService
from app.modules.tasks.models import Priority, Task, TaskStatus
from app.patterns.decorator import (
    CSVTaskExporter,
    JSONTaskExporter,
    SummaryHeaderExportDecorator,
    TimestampedExportDecorator,
)


def _tasks_fixture() -> list[Task]:
    return [
        Task(
            id=1,
            title="Finish report",
            priority=Priority.HIGH,
            status=TaskStatus.COMPLETED,
            category_id=1,
            due_date="2026-12-01",
        ),
        Task(
            id=2,
            title="Add OpenAPI docs",
            priority=Priority.HIGH,
            status=TaskStatus.PENDING,
            category_id=1,
            due_date="2026-11-29",
        ),
        Task(
            id=3,
            title="Refactor UI",
            priority=Priority.LOW,
            status=TaskStatus.PENDING,
            category_id=2,
            due_date="2026-12-10",
        ),
    ]


def test_analytics_service_computes_productivity_metrics():
    summary = AnalyticsService().summarize(_tasks_fixture(), today=date(2026, 12, 2))
    assert summary["total_tasks"] == 3
    assert summary["completed_tasks"] == 1
    assert summary["pending_tasks"] == 2
    assert summary["overdue_tasks"] == 1
    assert summary["completion_rate"] == 33.3
    assert summary["by_priority"] == {"low": 1, "medium": 0, "high": 2}


def test_decorator_exporters_compose_layers_dynamically():
    tasks = _tasks_fixture()
    base_json = JSONTaskExporter()
    decorated = SummaryHeaderExportDecorator(
        TimestampedExportDecorator(base_json, generated_at="2026-12-02T17:10:00+00:00")
    )

    payload = json.loads(decorated.export(tasks))
    assert payload["generated_at"] == "2026-12-02T17:10:00+00:00"
    assert payload["summary"]["total_tasks"] == 3
    assert payload["summary"]["completed_tasks"] == 1
    assert len(payload["tasks"]) == 3

    csv_output = TimestampedExportDecorator(
        CSVTaskExporter(), generated_at="2026-12-02T17:10:00+00:00"
    ).export(tasks)
    assert csv_output.startswith("# generated_at: 2026-12-02T17:10:00+00:00\n")
    assert "Finish report" in csv_output
