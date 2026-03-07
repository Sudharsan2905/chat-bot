from sqlalchemy.orm import Session
from app.components.session.session_repository import SessionRepository
from app.components.session.session_model import ChatSession
from app.components.session.session_schema import SessionCreate, SessionUpdate, SessionResponse, SessionListResponse
from app.core.exceptions import NotFoundException


class SessionService:
    def __init__(self, db: Session) -> None:
        self.repo = SessionRepository(db)

    def create_session(self, user_id: int, payload: SessionCreate) -> SessionResponse:
        session = ChatSession(
            title=payload.title,
            user_id=user_id,
            system_prompt=payload.system_prompt,
        )
        created = self.repo.create(session)
        return SessionResponse.model_validate(created)

    def get_sessions(self, user_id: int) -> SessionListResponse:
        sessions = self.repo.find_by_user(user_id)
        total = self.repo.count_by_user(user_id)
        return SessionListResponse(
            sessions=[SessionResponse.model_validate(s) for s in sessions],
            total=total,
        )

    def get_session(self, session_id: int, user_id: int) -> SessionResponse:
        session = self._get_user_session(session_id, user_id)
        return SessionResponse.model_validate(session)

    def update_session(self, session_id: int, user_id: int, payload: SessionUpdate) -> SessionResponse:
        session = self._get_user_session(session_id, user_id)
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(session, field, value)
        updated = self.repo.update(session)
        return SessionResponse.model_validate(updated)

    def delete_session(self, session_id: int, user_id: int) -> None:
        session = self._get_user_session(session_id, user_id)
        self.repo.delete(session)

    def _get_user_session(self, session_id: int, user_id: int) -> ChatSession:
        session = self.repo.find_by_id_and_user(session_id, user_id)
        if session is None:
            raise NotFoundException(message="Session not found", detail=f"Session {session_id} not found for this user")
        return session
