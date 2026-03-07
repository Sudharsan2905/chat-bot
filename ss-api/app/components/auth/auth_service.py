from sqlalchemy.orm import Session
from app.components.user.user_repository import UserRepository
from app.components.user.user_model import User
from app.components.auth.auth_schema import RegisterRequest, LoginRequest, TokenResponse
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.core.exceptions import ConflictException, UnauthorizedException


class AuthService:
    def __init__(self, db: Session) -> None:
        self.repo = UserRepository(db)

    def register(self, payload: RegisterRequest) -> TokenResponse:
        if self.repo.find_by_email(payload.email) is not None:
            raise ConflictException(message="Email already registered", detail=payload.email)
        if self.repo.find_by_username(payload.username) is not None:
            raise ConflictException(message="Username already taken", detail=payload.username)

        user = User(
            email=payload.email,
            username=payload.username,
            hashed_password=hash_password(payload.password),
            first_name=payload.first_name,
            last_name=payload.last_name,
        )
        created = self.repo.create(user)
        return self._generate_tokens(created.id)

    def login(self, payload: LoginRequest) -> TokenResponse:
        user = self.repo.find_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise UnauthorizedException(message="Invalid credentials", detail="Incorrect email or password")
        if not user.is_active:
            raise UnauthorizedException(message="Account deactivated", detail="Contact support to reactivate")
        return self._generate_tokens(user.id)

    def refresh(self, refresh_token: str) -> TokenResponse:
        user_id = decode_token(refresh_token, expected_type="refresh")
        user = self.repo.find_by_id(user_id)
        if user is None:
            raise UnauthorizedException(message="Invalid refresh token", detail="User not found")
        if not user.is_active:
            raise UnauthorizedException(message="Account deactivated", detail="Contact support to reactivate")
        return self._generate_tokens(user.id)

    @staticmethod
    def _generate_tokens(user_id: int) -> TokenResponse:
        return TokenResponse(
            access_token=create_access_token(user_id),
            refresh_token=create_refresh_token(user_id),
        )
