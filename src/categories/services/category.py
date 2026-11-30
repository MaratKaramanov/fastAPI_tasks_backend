from sqlalchemy.orm import Session

from src.categories.repositories.category import CategoryRepository
from src.categories.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate

class CategoryNotFoundError(Exception):
    pass

class CategoryService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = CategoryRepository(db)

    def list_categories(self) -> list[CategoryRead]:
        categories = self.repository.get_all()
        return [CategoryRead.model_validate(category) for category in categories]

    def create_category(self, payload: CategoryCreate) -> CategoryRead:
        category = self.repository.create_category(name=payload.name)
        self.db.commit()
        return CategoryRead.model_validate(category)

    def update_category(self, id: str, payload: CategoryUpdate) -> CategoryRead:
        category = self.repository.get_by_id(id=id)

        if category is None:
            raise CategoryNotFoundError()

        if payload.name is not None:
            category.name = payload.name

        self.db.commit()
        return CategoryRead.model_validate(category)
        
        

    def delete_category(self, id: str):
        category = self.repository.get_by_id(id=id)
        if category is None:
            raise CategoryNotFoundError()

        self.repository.delete_category(category=category)
        self.db.commit()