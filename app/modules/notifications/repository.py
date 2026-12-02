"""Notification repository interface and SQLite implementation."""

from __future__ import annotations

import sqlite3
from abc import ABC, abstractmethod

from app.core.database import DatabaseManager
from app.modules.notifications.models import Notification


class NotificationRepository(ABC):
    """Abstract persistence contract for notifications."""

    @abstractmethod
    def create(self, notification: Notification) -> Notification:
        raise NotImplementedError

    @abstractmethod
    def list_all(self, unread_only: bool = False) -> list[Notification]:
        raise NotImplementedError

    @abstractmethod
    def mark_as_read(self, notification_id: int) -> bool:
        raise NotImplementedError


class SQLiteNotificationRepository(NotificationRepository):
    """SQLite-backed notification persistence."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    @staticmethod
    def _row_to_notification(row: sqlite3.Row) -> Notification:
        return Notification(
            id=row["id"],
            task_id=row["task_id"],
            event_type=row["event_type"],
            message=row["message"],
            channel=row["channel"],
            is_read=bool(row["is_read"]),
            created_at=row["created_at"],
        )

    def create(self, notification: Notification) -> Notification:
        with self.db.connection() as conn:
            cur = conn.execute(
                """
                INSERT INTO notifications (task_id, event_type, message, channel, is_read, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    notification.task_id,
                    notification.event_type,
                    notification.message,
                    notification.channel,
                    int(notification.is_read),
                    notification.created_at,
                ),
            )
            notification.id = cur.lastrowid
        return notification

    def list_all(self, unread_only: bool = False) -> list[Notification]:
        sql = "SELECT * FROM notifications"
        if unread_only:
            sql += " WHERE is_read = 0"
        sql += " ORDER BY id DESC"
        with self.db.connection() as conn:
            rows = conn.execute(sql).fetchall()
        return [self._row_to_notification(r) for r in rows]

    def mark_as_read(self, notification_id: int) -> bool:
        with self.db.connection() as conn:
            cur = conn.execute(
                "UPDATE notifications SET is_read = 1 WHERE id = ?",
                (notification_id,),
            )
            return cur.rowcount > 0
