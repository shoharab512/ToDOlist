"""Domain model for task notifications."""

from __future__ import annotations

from dataclasses import dataclass, field

from app.modules.tasks.models import utc_now_iso


@dataclass
class Notification:
    """Persisted in-app or external notification record."""

    event_type: str
    message: str
    task_id: int | None = None
    channel: str = "in_app"
    is_read: bool = False
    id: int | None = None
    created_at: str = field(default_factory=utc_now_iso)
