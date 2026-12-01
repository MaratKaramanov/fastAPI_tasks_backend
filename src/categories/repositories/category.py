from sqlalchemy import select
from sqlalchemy.orm import Session

from src.categories.models.category import CategoryORM


class CategoryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[CategoryORM]:
        return list(self.db.scalars(select(CategoryORM)).all())

    def get_by_id(self, id: str) -> CategoryORM | None:
        return self.db.get(CategoryORM, id)

    def create_category(self, name: str) -> CategoryORM:
        new_category = CategoryORM(name=name)
        self.db.add(new_category)
        return new_category

    def delete_category(self, category: CategoryORM):
        self.db.delete(category)
