"""TDD tests for Observer pattern notifications with mocked external transport."""

from datetime import date
from unittest.mock import MagicMock

from app.core.database import DatabaseManager
from app.modules.notifications.repository import SQLiteNotificationRepository
from app.modules.notifications.service import NotificationService
from app.modules.tasks.models import Priority, Task, TaskStatus
from app.modules.tasks.repository import SQLiteTaskRepository
from app.modules.tasks.service import TaskService
from app.patterns.observer import (
    InAppNotificationObserver,
    TaskEvent,
    TaskEventBus,
    WebhookNotificationObserver,
)


def test_event_bus_notifies_multiple_observers_and_isolates_external_webhook():
    bus = TaskEventBus()
    mock_notif_repo = MagicMock()
    mock_transport = MagicMock()
    mock_transport.send.return_value = True

    bus.subscribe(InAppNotificationObserver(mock_notif_repo))
    bus.subscribe(WebhookNotificationObserver(endpoint="https://hooks.example.com/todo", transport=mock_transport))

    task = Task(id=42, title="Deploy CI", priority=Priority.HIGH)
    bus.publish(TaskEvent(event_type="task_created", task=task))

    mock_notif_repo.create.assert_called_once()
    mock_transport.send.assert_called_once()
    sent_url, sent_payload = mock_transport.send.call_args[0]
    assert sent_url == "https://hooks.example.com/todo"
    assert sent_payload["event_type"] == "task_created"
    assert sent_payload["task_id"] == 42


def test_task_service_emits_events_to_observer_bus_on_create_and_complete():
    mock_repo = MagicMock()
    created_task = Task(id=7, title="Verify Observer", status=TaskStatus.PENDING)
    mock_repo.create.return_value = created_task
    mock_repo.get_by_id.return_value = created_task
    mock_repo.update.side_effect = lambda t: t

    bus = TaskEventBus()
    mock_observer = MagicMock()
    bus.subscribe(mock_observer)

    service = TaskService(repository=mock_repo, event_bus=bus)
    service.create_task(title="Verify Observer")
    service.complete_task(7)

    assert mock_observer.on_event.call_count == 2
    event_types = [call.args[0].event_type for call in mock_observer.on_event.call_args_list]
    assert event_types == ["task_created", "task_completed"]


def test_notification_service_persists_overdue_alerts_and_marks_read(tmp_path):
    db = DatabaseManager(tmp_path / "notif.db")
    db.init_db()
    task_repo = SQLiteTaskRepository(db)
    notif_repo = SQLiteNotificationRepository(db)

    bus = TaskEventBus()
    bus.subscribe(InAppNotificationObserver(notif_repo))

    task_service = TaskService(task_repo, event_bus=bus)
    t1 = task_service.create_task(title="Overdue assignment", due_date="2026-11-30")
    notif_service = NotificationService(notif_repo, event_bus=bus)

    triggered = notif_service.check_overdue_tasks([t1], today=date(2026, 12, 2))
    assert len(triggered) == 1

    unread = notif_service.list_notifications(unread_only=True)
    assert len(unread) == 2  # task_created + task_overdue
    assert notif_service.mark_as_read(unread[0].id) is True
    assert len(notif_service.list_notifications(unread_only=True)) == 1
