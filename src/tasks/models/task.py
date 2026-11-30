from src.db.base import Base

from sqlalchemy.orm import mapped_column, Mapped

class TaskORM(Base):
    __tablename__ = 'tasks'

    title: Mapped[str]
    completed: Mapped[bool] = mapped_column(default=False)