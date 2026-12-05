from unittest.mock import Mock

import pytest

from src.tasks.models.task import TaskORM
from src.tasks.schemas.task import TaskCreate, TaskRead, TaskUpdate
from src.tasks.services.task import TaskNotFoundError, TaskService


def test_list_tasks_return_pydantic_schemas(
    task_service: TaskService, task_repository_mock: Mock
) -> None:

    task_repository_mock.get_all.return_value = [
        TaskORM(id="task-1", title="Работа над тестами", completed=True),
        TaskORM(id="task-2", title="Написанные тесты", completed=False),
    ]

    result = task_service.list_tasks()
    assert result == [
        TaskRead(id="task-1", title="Работа над тестами", completed=True),
        TaskRead(id="task-2", title="Написанные тесты", completed=False),
    ]


def test_create_task_commits_created_task(
    db_mock: Mock, task_repository_mock: Mock, task_service: TaskService
) -> None:
    created_task = TaskORM(id="task-1", title="Сюда джони", completed=False)
    task_repository_mock.create.return_value = created_task

    result = task_service.create_task(TaskCreate(title="Сюда джони"))

    task_repository_mock.create.assert_called_once_with(title="Сюда джони")
    db_mock.commit.assert_called_once_with()

    assert result.model_dump() == {
        "id": "task-1",
        "title": "Сюда джони",
        "completed": False,
    }


@pytest.mark.parametrize(
    argnames=("payload", "expected_title", "expected_completed"),
    argvalues=[
        pytest.param(
            TaskUpdate(title="Заголовок-1"),
            "Заголовок-1",
            False,
        ),
        pytest.param(
            TaskUpdate(completed=True),
            "Старый заголовок",
            True,
        ),
        pytest.param(
            TaskUpdate(title="Заголовок-2", completed=True),
            "Заголовок-2",
            True,
        ),
    ],
)
def test_update_task_updates_only_passed_fields(
    db_mock: Mock,
    task_repository_mock: Mock,
    task_service: TaskService,
    payload: TaskUpdate,
    expected_title: str,
    expected_completed: bool,
) -> None:
    task = TaskORM(id="task-1", title="Старый заголовок", completed=False)
    task_repository_mock.get_by_id.return_value = task

    result = task_service.update_task(id="task-1", payload=payload)

    task_repository_mock.get_by_id.assert_called_once_with("task-1")
    db_mock.commit.assert_called_once_with()

    assert result.model_dump() == {
        "id": "task-1",
        "title": expected_title,
        "completed": expected_completed,
    }


def test_update_task_raises_when_task_not_found(
    task_service: TaskService,
    task_repository_mock: Mock,
    db_mock: Mock,
) -> None:
    task_repository_mock.get_by_id.return_value = None

    with pytest.raises(TaskNotFoundError):
        task_service.update_task("not_exist", payload=TaskUpdate(title="Нету"))

    db_mock.commit.assert_not_called()
