from sqlalchemy.orm import Session
from app.components.session.session_model import ChatSession


class SessionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def find_by_id(self, session_id: int) -> ChatSession | None:
        return self.db.query(ChatSession).filter(ChatSession.id == session_id).first()

    def find_by_user(self, user_id: int) -> list[ChatSession]:
        return (
            self.db.query(ChatSession)
            .filter(ChatSession.user_id == user_id)
            .order_by(ChatSession.updated_at.desc().nullslast(), ChatSession.created_at.desc())
            .all()
        )

    def find_by_id_and_user(self, session_id: int, user_id: int) -> ChatSession | None:
        return (
            self.db.query(ChatSession)
            .filter(ChatSession.id == session_id, ChatSession.user_id == user_id)
            .first()
        )

    def create(self, session: ChatSession) -> ChatSession:
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def update(self, session: ChatSession) -> ChatSession:
        self.db.commit()
        self.db.refresh(session)
        return session

    def delete(self, session: ChatSession) -> None:
        self.db.delete(session)
        self.db.commit()

    def count_by_user(self, user_id: int) -> int:
        return self.db.query(ChatSession).filter(ChatSession.user_id == user_id).count()
