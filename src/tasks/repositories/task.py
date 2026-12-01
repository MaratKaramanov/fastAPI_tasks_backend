from sqlalchemy import select
from sqlalchemy.orm import Session

from src.tasks.models.task import TaskORM


class TaskRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> list[TaskORM]:
        return list(self.db.scalars(select(TaskORM)).all())

    def get_by_id(self, id: str) -> TaskORM | None:
        return self.db.get(TaskORM, id)

    def create(self, title: str) -> TaskORM:
        task = TaskORM(title=title, completed=False)
        self.db.add(task)
        return task

    def delete(self, task: TaskORM) -> None:
        self.db.delete(task)
