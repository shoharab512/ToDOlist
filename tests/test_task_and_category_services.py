"""TDD unit tests for TaskService & CategoryService using mocked repositories and SQLite."""

from unittest.mock import MagicMock

import pytest

from app.core.database import DatabaseManager
from app.modules.categories.models import Category
from app.modules.categories.repository import SQLiteCategoryRepository
from app.modules.categories.service import CategoryService
from app.modules.tasks.models import Priority, Task, TaskStatus
from app.modules.tasks.repository import SQLiteTaskRepository
from app.modules.tasks.service import TaskService


def test_task_service_create_uses_mocked_repository():
    mock_repo = MagicMock()
    expected = Task(id=1, title="Write TDD tests", priority=Priority.HIGH)
    mock_repo.create.return_value = expected

    service = TaskService(repository=mock_repo)
    created = service.create_task(title="Write TDD tests", task_type="urgent")

    assert created.id == 1
    mock_repo.create.assert_called_once()
    saved_arg = mock_repo.create.call_args[0][0]
    assert saved_arg.priority == Priority.HIGH
    assert "urgent" in saved_arg.tags


def test_task_service_rejects_empty_title_before_hitting_repository():
    mock_repo = MagicMock()
    service = TaskService(repository=mock_repo)

    with pytest.raises(ValueError, match="Title cannot be empty"):
        service.create_task(title="   ")

    mock_repo.create.assert_not_called()


def test_task_service_complete_task_with_mocked_repo():
    mock_repo = MagicMock()
    pending = Task(id=10, title="Demo task", status=TaskStatus.PENDING)
    mock_repo.get_by_id.return_value = pending
    mock_repo.update.side_effect = lambda task: task

    service = TaskService(repository=mock_repo)
    completed = service.complete_task(10)

    assert completed.status == TaskStatus.COMPLETED
    assert completed.completed_at is not None
    mock_repo.update.assert_called_once()


def test_category_service_prevents_duplicate_names_with_mock():
    mock_cat_repo = MagicMock()
    mock_cat_repo.get_by_name.return_value = Category(id=1, name="Academic", color="#4f46e5")

    service = CategoryService(repository=mock_cat_repo)
    with pytest.raises(ValueError, match="already exists"):
        service.create_category(name="Academic")

    mock_cat_repo.create.assert_not_called()


def test_sqlite_repositories_persist_categories_and_tasks(tmp_path):
    db = DatabaseManager(tmp_path / "test_taskflow.db")
    db.init_db()

    cat_service = CategoryService(SQLiteCategoryRepository(db))
    task_service = TaskService(SQLiteTaskRepository(db))

    cat = cat_service.create_category(name="University", color="#0ea5e9")
    assert cat.id is not None

    task = task_service.create_task(
        title="Prepare UML diagram",
        description="Class diagram for patterns",
        category_id=cat.id,
        tags=["cse3206"],
    )
    assert task.id is not None
    assert task.category_id == cat.id

    fetched = task_service.get_task(task.id)
    assert fetched is not None
    assert fetched.title == "Prepare UML diagram"
    assert fetched.tags == ["cse3206"]

    completed = task_service.complete_task(task.id)
    assert completed.status == TaskStatus.COMPLETED

    assert task_service.delete_task(task.id) is True
    assert task_service.get_task(task.id) is None
