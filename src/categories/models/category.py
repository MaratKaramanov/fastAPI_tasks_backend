from sqlalchemy.orm import Mapped

from src.db.base import Base


class CategoryORM(Base):
    __tablename__ = "categories"
    name: Mapped[str]
