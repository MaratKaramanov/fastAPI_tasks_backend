from unittest.mock import Mock

import pytest

from src.categories.models.category import CategoryORM
from src.categories.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from src.categories.services.category import CategoryNotFoundError, CategoryService


def test_list_categories_return_pydantic_schemas(
    category_service: CategoryService,
    category_repository_mock: Mock,
) -> None:
    category_repository_mock.get_all.return_value = [
        CategoryORM(id="category-1", name="Работа"),
        CategoryORM(id="category-2", name="Еда"),
    ]

    result = category_service.list_categories()

    assert result == [
        CategoryRead(id="category-1", name="Работа"),
        CategoryRead(id="category-2", name="Еда"),
    ]


def test_create_category_commits_created_category(
    category_service: CategoryService,
    db_mock: Mock,
    category_repository_mock: Mock,
) -> None:
    created_category = CategoryORM(id="category-1", name="Работа")
    category_repository_mock.create_category.return_value = created_category

    result = category_service.create_category(CategoryCreate(name="Работа"))

    category_repository_mock.create_category.assert_called_once_with(name="Работа")
    db_mock.commit.assert_called_once_with()

    assert result.model_dump() == {
        "id": "category-1",
        "name": "Работа",
    }


@pytest.mark.parametrize(
    argnames=("payload", "exp_name"),
    argvalues=[
        pytest.param(
            CategoryUpdate(name="Новая задача"),
            "Новая задача",
        ),
        pytest.param(
            CategoryUpdate(name=None),
            "Старая задача",
        ),
    ],
)
def test_update_category_updates_only_passed_fields(
    db_mock: Mock,
    category_repository_mock: Mock,
    category_service: CategoryService,
    payload: CategoryUpdate,
    exp_name: str,
) -> None:
    category = CategoryORM(id="category-1", name="Старая задача")
    category_repository_mock.get_by_id.return_value = category

    result = category_service.update_category(id="category-1", payload=payload)

    category_repository_mock.get_by_id.assert_called_once_with(id="category-1")
    db_mock.commit.assert_called_once_with()

    assert result == CategoryRead(id="category-1", name=exp_name)


def test_update_category_raises_when_category_not_found(
    db_mock: Mock,
    category_repository_mock: Mock,
    category_service: CategoryService,
) -> None:
    category_repository_mock.get_by_id.return_value = None

    with pytest.raises(CategoryNotFoundError):
        category_service.update_category(
            id="not_exist", payload=CategoryUpdate(name="none")
        )

    db_mock.commit.assert_not_called()
