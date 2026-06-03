from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends

from app.schemas.request.category_request import CategoryCreateRequest,CategoryUpdateRequest
from app.schemas.response.category_response import CategoryResponse
from app.services.category_service import CategoryService
from app.exceptions.app_exception import ResourceNotFound
from app.utils.dependencies import get_db, require_admin_and_manager
from app.utils.response import response_success

category_router = APIRouter()

@category_router.post("")
def create_category(
    data: CategoryCreateRequest,
    db: Session = Depends(get_db),
    _ = Depends(require_admin_and_manager()),
):
    res = CategoryService(db).add(data)
    return response_success(res)

@category_router.get("")
def get_all_categories(
    db: Session = Depends(get_db),
    _ = Depends(require_admin_and_manager()),
):
    res = CategoryService(db).get_all()
    response_data = [CategoryResponse.model_validate(cate) for cate in res]
    return response_success(response_data)
    
@category_router.get("/{category_id}")
def get_category_by_id(
    category_id: int,
    db: Session = Depends(get_db),
    _ = Depends(require_admin_and_manager()),
):
    detail_category = CategoryService(db).get_one(category_id)
    if detail_category is None:
        raise ResourceNotFound()

    response_data = CategoryResponse.model_validate(detail_category)
    return response_success(response_data)

@category_router.put("/{category_id}")
def update_category(
    category_id: int,
    payload: CategoryUpdateRequest,
    db: Session = Depends(get_db),
    _ = Depends(require_admin_and_manager()),
):
    updated_category = CategoryService(db).update(category_id, payload)
    if updated_category is None:
        raise ResourceNotFound()

    response_data = CategoryResponse.model_validate(updated_category)
    return response_success(response_data)
