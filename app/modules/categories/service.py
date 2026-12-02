"""Business logic for Category management."""

from __future__ import annotations

from app.modules.categories.models import Category
from app.modules.categories.repository import CategoryRepository


class CategoryService:
    """Manages task categories with uniqueness validation."""

    def __init__(self, repository: CategoryRepository) -> None:
        self.repository = repository

    def create_category(self, name: str, color: str = "#4f46e5") -> Category:
        cleaned = name.strip()
        if not cleaned:
            raise ValueError("Category name cannot be empty")
        if self.repository.get_by_name(cleaned) is not None:
            raise ValueError(f"Category '{cleaned}' already exists")
        return self.repository.create(Category(name=cleaned, color=color))

    def list_categories(self) -> list[Category]:
        return self.repository.list_all()

    def delete_category(self, category_id: int) -> bool:
        return self.repository.delete(category_id)
