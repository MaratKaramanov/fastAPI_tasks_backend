from fastapi import Depends
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.tasks.services.task import TaskService
from src.categories.services.category import CategoryService

def get_task_service(db: Session = Depends(get_db)):
    return TaskService(db=db)

def get_category_service(db: Session = Depends(get_db)):
    return CategoryService(db=db)

