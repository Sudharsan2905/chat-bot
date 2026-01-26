from sqlalchemy.orm import Session
from typing import Optional
from app.modules.user.user_schema import UserResponse


class UserRepository():
    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, user_id: int) -> Optional[UserResponse]:
        return self.db.query(User)