"""Category repository interface and SQLite implementation."""

from __future__ import annotations

import sqlite3
from abc import ABC, abstractmethod

from app.core.database import DatabaseManager
from app.modules.categories.models import Category


class CategoryRepository(ABC):
    """Abstract persistence contract for categories."""

    @abstractmethod
    def create(self, category: Category) -> Category:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> list[Category]:
        raise NotImplementedError

    @abstractmethod
    def get_by_name(self, name: str) -> Category | None:
        raise NotImplementedError

    @abstractmethod
    def delete(self, category_id: int) -> bool:
        raise NotImplementedError


class SQLiteCategoryRepository(CategoryRepository):
    """SQLite-backed category persistence."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    @staticmethod
    def _row_to_category(row: sqlite3.Row) -> Category:
        return Category(
            id=row["id"],
            name=row["name"],
            color=row["color"],
            created_at=row["created_at"],
        )

    def create(self, category: Category) -> Category:
        with self.db.connection() as conn:
            cur = conn.execute(
                "INSERT INTO categories (name, color, created_at) VALUES (?, ?, ?)",
                (category.name, category.color, category.created_at),
            )
            category.id = cur.lastrowid
        return category

    def list_all(self) -> list[Category]:
        with self.db.connection() as conn:
            rows = conn.execute("SELECT * FROM categories ORDER BY name ASC").fetchall()
        return [self._row_to_category(r) for r in rows]

    def get_by_name(self, name: str) -> Category | None:
        with self.db.connection() as conn:
            row = conn.execute(
                "SELECT * FROM categories WHERE LOWER(name) = LOWER(?)", (name.strip(),)
            ).fetchone()
        return self._row_to_category(row) if row else None

    def delete(self, category_id: int) -> bool:
        with self.db.connection() as conn:
            cur = conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
            return cur.rowcount > 0
