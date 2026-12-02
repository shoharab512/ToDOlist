"""Productivity analytics service computing completion and overdue metrics."""

from __future__ import annotations

from collections import Counter
from datetime import date
from typing import Any

from app.modules.tasks.models import Priority, Task, TaskStatus
from app.patterns.strategy import OverdueFilterStrategy


class AnalyticsService:
    """Computes task completion, overdue, priority, and category breakdowns."""

    def summarize(self, tasks: list[Task], today: date | None = None) -> dict[str, Any]:
        total = len(tasks)
        completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        pending = total - completed
        overdue = len(OverdueFilterStrategy(today=today).filter(tasks))
        rate = round((completed / total) * 100, 1) if total else 0.0

        priority_counts = Counter(t.priority.value for t in tasks)
        by_priority = {p.value: priority_counts.get(p.value, 0) for p in Priority}

        by_category: dict[str, int] = {}
        for task in tasks:
            key = str(task.category_id) if task.category_id is not None else "uncategorized"
            by_category[key] = by_category.get(key, 0) + 1

        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "pending_tasks": pending,
            "overdue_tasks": overdue,
            "completion_rate": rate,
            "by_priority": by_priority,
            "by_category": by_category,
        }
