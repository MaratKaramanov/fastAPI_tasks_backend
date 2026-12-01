from fastapi import APIRouter, Depends, HTTPException, status

from src.api.dependencies import get_category_service
from src.categories.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from src.categories.services.category import CategoryNotFoundError, CategoryService

router = APIRouter(prefix="/categories", tags=["categories"])


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreate, service: CategoryService = Depends(get_category_service)
) -> CategoryRead:
    return service.create_category(payload=payload)


@router.get("", response_model=list[CategoryRead])
def all_categories(
    service: CategoryService = Depends(get_category_service),
) -> list[CategoryRead]:
    return service.list_categories()


@router.patch("/{id}", response_model=CategoryRead)
def update_category(
    id: str,
    payload: CategoryUpdate,
    service: CategoryService = Depends(get_category_service),
) -> CategoryRead:
    try:
        return service.update_category(id=id, payload=payload)
    except CategoryNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена"
        )


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(id: str, service: CategoryService = Depends(get_category_service)):
    try:
        service.delete_category(id=id)
    except CategoryNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Категория не найдена"
        )
