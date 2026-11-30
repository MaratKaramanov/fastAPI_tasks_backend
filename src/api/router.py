from fastapi import APIRouter

from src.tasks.router.tasks import router as task_router
from src.categories.router.categories import router as category_router

api_router = APIRouter()
api_router.include_router(task_router)
api_router.include_router(category_router)

