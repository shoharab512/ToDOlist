"""Notification query and overdue reminder evaluation service."""

from __future__ import annotations

from datetime import date

from app.modules.notifications.models import Notification
from app.modules.notifications.repository import NotificationRepository
from app.modules.tasks.models import Task
from app.patterns.observer import TaskEvent, TaskEventBus
from app.patterns.strategy import OverdueFilterStrategy


class NotificationService:
    """Coordinates notification retrieval and overdue reminder emission."""

    def __init__(self, repository: NotificationRepository, event_bus: TaskEventBus) -> None:
        self.repository = repository
        self.event_bus = event_bus

    def list_notifications(self, unread_only: bool = False) -> list[Notification]:
        return self.repository.list_all(unread_only=unread_only)

    def mark_as_read(self, notification_id: int) -> bool:
        return self.repository.mark_as_read(notification_id)

    def check_overdue_tasks(self, tasks: list[Task], today: date | None = None) -> list[Task]:
        overdue = OverdueFilterStrategy(today=today).filter(tasks)
        for task in overdue:
            self.event_bus.publish(TaskEvent(event_type="task_overdue", task=task))
        return overdue
