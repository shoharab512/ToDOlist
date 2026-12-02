"""Tests for automatic rescheduling of recurring tasks on completion."""

from app.core.database import DatabaseManager
from app.modules.tasks.models import TaskStatus
from app.modules.tasks.repository import SQLiteTaskRepository
from app.modules.tasks.service import TaskService


def test_completing_recurring_task_schedules_next_occurrence(tmp_path):
    db = DatabaseManager(tmp_path / "recurring.db")
    db.init_db()
    service = TaskService(SQLiteTaskRepository(db))

    first = service.create_task(
        title="Weekly git backup",
        task_type="recurring",
        recurrence_days=7,
        due_date="2026-12-01",
    )
    completed = service.complete_task(first.id)
    assert completed.status == TaskStatus.COMPLETED

    all_tasks = service.list_tasks()
    assert len(all_tasks) == 2
    pending = [t for t in all_tasks if t.status == TaskStatus.PENDING]
    assert len(pending) == 1
    assert pending[0].due_date == "2026-12-08"
    assert pending[0].recurrence_days == 7
