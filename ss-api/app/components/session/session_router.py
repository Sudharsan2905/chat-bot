from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.common.dependencies import get_db, get_current_user
from app.common.response import success_response
from app.components.user.user_model import User
from app.components.session.session_service import SessionService
from app.components.session.session_schema import SessionCreate, SessionUpdate

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.post("", status_code=201)
def create_session(
    payload: SessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = SessionService(db)
    session = service.create_session(current_user.id, payload)
    return success_response(data=session.model_dump(mode="json"), message="Session created", status_code=201)


@router.get("")
def list_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = SessionService(db)
    result = service.get_sessions(current_user.id)
    return success_response(data=result.model_dump(mode="json"), message="Sessions retrieved")


@router.get("/{session_id}")
def get_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = SessionService(db)
    session = service.get_session(session_id, current_user.id)
    return success_response(data=session.model_dump(mode="json"), message="Session retrieved")


@router.put("/{session_id}")
def update_session(
    session_id: int,
    payload: SessionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = SessionService(db)
    session = service.update_session(session_id, current_user.id, payload)
    return success_response(data=session.model_dump(mode="json"), message="Session updated")


@router.delete("/{session_id}")
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = SessionService(db)
    service.delete_session(session_id, current_user.id)
    return success_response(data=None, message="Session deleted")
