from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from collections.abc import Generator
from app.core.security import decode_token
from app.core.exceptions import UnauthorizedException, NotFoundException

bearer_scheme = HTTPBearer()


def get_db(request: Request) -> Generator[Session, None, None]:
    session_factory = request.app.state.session_factory
    db = session_factory()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> object:
    from app.components.user.user_model import User

    user_id = decode_token(credentials.credentials, expected_type="access")
    user: User | None = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise NotFoundException(message="User not found", detail=f"User with id {user_id} does not exist")
    if not user.is_active:
        raise UnauthorizedException(message="Inactive user", detail="User account is deactivated")
    return user
