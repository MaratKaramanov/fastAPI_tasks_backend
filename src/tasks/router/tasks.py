from fastapi import APIRouter, Depends, HTTPException, status

from src.api.dependencies import get_task_service
from src.tasks.schemas.task import TaskCreate, TaskRead, TaskUpdate
from src.tasks.services.task import TaskNotFoundError, TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskRead])
def get_tasks(service: TaskService = Depends(get_task_service)) -> list[TaskRead]:
    return service.list_tasks()


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate, service: TaskService = Depends(get_task_service)
) -> TaskRead:
    return service.create_task(payload=payload)


@router.patch("/{id}", response_model=TaskRead)
def update_task(
    id: str, payload: TaskUpdate, service: TaskService = Depends(get_task_service)
):
    try:
        return service.update_task(id=id, payload=payload)
    except TaskNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена"
        )


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(id: str, service: TaskService = Depends(get_task_service)):
    try:
        service.delete_task(id=id)
    except TaskNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена"
        )
