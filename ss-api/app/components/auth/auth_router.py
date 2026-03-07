from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.common.dependencies import get_db
from app.common.response import success_response
from app.components.auth.auth_schema import RegisterRequest, LoginRequest, RefreshRequest
from app.components.auth.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=201)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = AuthService(db)
    tokens = service.register(payload)
    return success_response(data=tokens.model_dump(), message="User registered successfully", status_code=201)


@router.post("/login")
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = AuthService(db)
    tokens = service.login(payload)
    return success_response(data=tokens.model_dump(), message="Login successful")


@router.post("/refresh")
def refresh_token(
    payload: RefreshRequest,
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = AuthService(db)
    tokens = service.refresh(payload.refresh_token)
    return success_response(data=tokens.model_dump(), message="Token refreshed successfully")
