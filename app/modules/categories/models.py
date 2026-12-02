"""Domain model for Task categories."""

from __future__ import annotations

from dataclasses import dataclass, field

from app.modules.tasks.models import utc_now_iso


@dataclass
class Category:
    """Category grouping tasks by area or project."""

    name: str
    color: str = "#4f46e5"
    id: int | None = None
    created_at: str = field(default_factory=utc_now_iso)
