from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.common.dependencies import get_db, get_current_user
from app.common.response import success_response
from app.components.user.user_model import User
from app.components.user.user_service import UserService
from app.components.user.user_schema import UserUpdate, UserResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me")
def get_current_user_profile(
    current_user: User = Depends(get_current_user),
) -> JSONResponse:
    user_data = UserResponse.model_validate(current_user)
    return success_response(data=user_data.model_dump(mode="json"), message="User profile retrieved")


@router.put("/me")
def update_current_user(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = UserService(db)
    user_data = service.update_user(current_user.id, payload)
    return success_response(data=user_data.model_dump(mode="json"), message="User profile updated")


@router.delete("/me", status_code=200)
def delete_current_user(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = UserService(db)
    service.delete_user(current_user.id)
    return success_response(data=None, message="User deleted successfully")
