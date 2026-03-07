from sqlalchemy.orm import Session
from app.components.chat.chat_model import ChatMessage


class ChatRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, message: ChatMessage) -> ChatMessage:
        self.db.add(message)
        self.db.commit()
        self.db.refresh(message)
        return message

    def create_pair(self, user_msg: ChatMessage, assistant_msg: ChatMessage) -> tuple[ChatMessage, ChatMessage]:
        self.db.add(user_msg)
        self.db.add(assistant_msg)
        self.db.commit()
        self.db.refresh(user_msg)
        self.db.refresh(assistant_msg)
        return user_msg, assistant_msg

    def find_by_session(self, session_id: int, limit: int = 50) -> list[ChatMessage]:
        return (
            self.db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.asc())
            .limit(limit)
            .all()
        )

    def count_by_session(self, session_id: int) -> int:
        return self.db.query(ChatMessage).filter(ChatMessage.session_id == session_id).count()
