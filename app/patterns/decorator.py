"""Structural Design Pattern: Decorator for composable task export formats."""

from __future__ import annotations

import csv
import io
import json
from abc import ABC, abstractmethod
from dataclasses import asdict
from datetime import datetime, timezone

from app.modules.analytics.service import AnalyticsService
from app.modules.tasks.models import Task


class TaskExporter(ABC):
    """Component interface for serializing task collections."""

    format_name: str = "text"

    @abstractmethod
    def export(self, tasks: list[Task]) -> str:
        raise NotImplementedError


class JSONTaskExporter(TaskExporter):
    """Concrete Component exporting tasks as structured JSON."""

    format_name = "json"

    def export(self, tasks: list[Task]) -> str:
        serialized = []
        for task in tasks:
            item = asdict(task)
            item["priority"] = task.priority.value
            item["status"] = task.status.value
            item["task_type"] = task.task_type.value
            serialized.append(item)
        return json.dumps({"tasks": serialized}, indent=2)


class CSVTaskExporter(TaskExporter):
    """Concrete Component exporting tasks as RFC-4180 CSV."""

    format_name = "csv"

    def export(self, tasks: list[Task]) -> str:
        buf = io.StringIO()
        writer = csv.writer(buf)
        writer.writerow(["id", "title", "priority", "status", "task_type", "due_date", "category_id"])
        for t in tasks:
            writer.writerow(
                [t.id, t.title, t.priority.value, t.status.value, t.task_type.value, t.due_date or "", t.category_id or ""]
            )
        return buf.getvalue()


class ExporterDecorator(TaskExporter):
    """Base Decorator delegating to a wrapped TaskExporter."""

    def __init__(self, wrapped: TaskExporter) -> None:
        self._wrapped = wrapped
        self.format_name = wrapped.format_name

    def export(self, tasks: list[Task]) -> str:
        return self._wrapped.export(tasks)


class TimestampedExportDecorator(ExporterDecorator):
    """Adds an ISO-8601 generation timestamp to JSON or CSV output."""

    def __init__(self, wrapped: TaskExporter, generated_at: str | None = None) -> None:
        super().__init__(wrapped)
        self.generated_at = generated_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat()

    def export(self, tasks: list[Task]) -> str:
        raw = super().export(tasks)
        if self.format_name == "json":
            data = json.loads(raw)
            data["generated_at"] = self.generated_at
            return json.dumps(data, indent=2)
        return f"# generated_at: {self.generated_at}\n{raw}"


class SummaryHeaderExportDecorator(ExporterDecorator):
    """Enriches an export with AnalyticsService productivity summary metrics."""

    def export(self, tasks: list[Task]) -> str:
        raw = super().export(tasks)
        summary = AnalyticsService().summarize(tasks)
        if self.format_name == "json":
            data = json.loads(raw)
            data["summary"] = summary
            return json.dumps(data, indent=2)
        return (
            f"# summary: total={summary['total_tasks']} "
            f"completed={summary['completed_tasks']} "
            f"completion_rate={summary['completion_rate']}%\n{raw}"
        )
