"""TDD tests for the Factory Method pattern (Creational) in task creation."""

import pytest

from app.modules.tasks.models import Priority, TaskStatus, TaskType
from app.patterns.factory import (
    RecurringTaskFactory,
    StandardTaskFactory,
    TaskFactoryRegistry,
    UrgentTaskFactory,
)


def test_standard_task_factory_creates_default_task():
    task = StandardTaskFactory().create(title="Read CSE 3206 slides", description="Chapter 4")
    assert task.title == "Read CSE 3206 slides"
    assert task.description == "Chapter 4"
    assert task.priority == Priority.MEDIUM
    assert task.status == TaskStatus.PENDING
    assert task.task_type == TaskType.STANDARD
    assert task.recurrence_days is None


def test_urgent_task_factory_forces_high_priority_and_adds_urgent_tag():
    task = UrgentTaskFactory().create(
        title="Submit reflection essay",
        priority=Priority.LOW,
        tags=["ruet"],
    )
    assert task.priority == Priority.HIGH
    assert task.task_type == TaskType.URGENT
    assert "urgent" in task.tags
    assert "ruet" in task.tags
    assert task.due_date is not None


def test_recurring_task_factory_requires_positive_recurrence_days():
    with pytest.raises(ValueError, match="recurrence_days"):
        RecurringTaskFactory().create(title="Backup DB", recurrence_days=0)

    task = RecurringTaskFactory().create(title="Weekly review", recurrence_days=7)
    assert task.task_type == TaskType.RECURRING
    assert task.recurrence_days == 7
    assert task.due_date is not None


def test_factory_registry_dispatches_and_rejects_unknown_type():
    task = TaskFactoryRegistry.create_task("urgent", title="Fix CI pipeline")
    assert task.task_type == TaskType.URGENT
    assert task.priority == Priority.HIGH

    with pytest.raises(ValueError, match="Unsupported task_type"):
        TaskFactoryRegistry.create_task("unknown_kind", title="Invalid")
