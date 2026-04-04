from sqlalchemy.orm import Session
from app.components.user.user_repository import UserRepository
from app.components.user.user_schema import UserUpdate, UserResponse
from app.core.exceptions import NotFoundException


class UserService:
    def __init__(self, db: Session) -> None:
        self.repo = UserRepository(db)

    def get_user(self, user_id: int) -> UserResponse:
        user = self.repo.find_by_id(user_id)
        if user is None:
            raise NotFoundException(
                message="User not found",
                detail=f"User with id {user_id} does not exist",
            )
        return UserResponse.model_validate(user)

    def update_user(self, user_id: int, payload: UserUpdate) -> UserResponse:
        user = self.repo.find_by_id(user_id)
        if user is None:
            raise NotFoundException(
                message="User not found",
                detail=f"User with id {user_id} does not exist",
            )
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        updated = self.repo.update(user)
        return UserResponse.model_validate(updated)

    def delete_user(self, user_id: int) -> None:
        user = self.repo.find_by_id(user_id)
        if user is None:
            raise NotFoundException(
                message="User not found",
                detail=f"User with id {user_id} does not exist",
            )
        self.repo.delete(user)
