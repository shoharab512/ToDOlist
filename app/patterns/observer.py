"""Behavioral Design Pattern: Observer for decoupled task lifecycle events."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Protocol

import httpx

from app.modules.notifications.models import Notification
from app.modules.notifications.repository import NotificationRepository
from app.modules.tasks.models import Task


@dataclass(frozen=True)
class TaskEvent:
    """Immutable event payload emitted when task state changes."""

    event_type: str
    task: Task


class TaskObserver(ABC):
    """Subscriber interface reacting to TaskEvent notifications."""

    @abstractmethod
    def on_event(self, event: TaskEvent) -> None:
        raise NotImplementedError


class NotificationTransport(Protocol):
    """External network transport abstraction (mocked in unit tests)."""

    def send(self, endpoint: str, payload: dict[str, Any]) -> bool: ...


class HttpxWebhookTransport:
    """Real HTTP webhook sender using httpx."""

    def send(self, endpoint: str, payload: dict[str, Any]) -> bool:
        resp = httpx.post(endpoint, json=payload, timeout=3.0)
        return 200 <= resp.status_code < 300


class InAppNotificationObserver(TaskObserver):
    """Persists task events as unread in-app notifications."""

    def __init__(self, repository: NotificationRepository) -> None:
        self.repository = repository

    def on_event(self, event: TaskEvent) -> None:
        messages = {
            "task_created": f"New task created: '{event.task.title}' [{event.task.priority.value}]",
            "task_completed": f"Task completed: '{event.task.title}'",
            "task_reopened": f"Task reopened: '{event.task.title}'",
            "task_overdue": f"Task overdue: '{event.task.title}' (due {event.task.due_date})",
        }
        msg = messages.get(event.event_type, f"{event.event_type}: {event.task.title}")
        self.repository.create(
            Notification(
                task_id=event.task.id,
                event_type=event.event_type,
                message=msg,
                channel="in_app",
            )
        )


class WebhookNotificationObserver(TaskObserver):
    """Forwards task events to an external webhook via an injectable transport."""

    def __init__(self, endpoint: str, transport: NotificationTransport | None = None) -> None:
        self.endpoint = endpoint
        self.transport = transport or HttpxWebhookTransport()

    def on_event(self, event: TaskEvent) -> None:
        self.transport.send(
            self.endpoint,
            {
                "event_type": event.event_type,
                "task_id": event.task.id,
                "title": event.task.title,
                "priority": event.task.priority.value,
                "status": event.task.status.value,
            },
        )


class TaskEventBus:
    """Subject/Publisher managing Observer subscriptions and dispatching events."""

    def __init__(self) -> None:
        self._observers: list[TaskObserver] = []

    def subscribe(self, observer: TaskObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer: TaskObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def publish(self, event: TaskEvent) -> None:
        for observer in list(self._observers):
            observer.on_event(event)
