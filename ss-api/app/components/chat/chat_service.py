import json
import logging
from collections.abc import AsyncGenerator
from sqlalchemy.orm import Session
from openai import OpenAI
from chromadb.api.models.Collection import Collection
from app.core.config import get_settings
from app.components.chat.chat_repository import ChatRepository
from app.components.chat.chat_model import ChatMessage
from app.components.chat.chat_schema import ChatHistoryResponse, MessageResponse
from app.components.session.session_repository import SessionRepository
from app.core.exceptions import NotFoundException

logger = logging.getLogger(__name__)

DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful AI assistant. Use the provided context to answer questions accurately. "
    "If the context doesn't contain relevant information, say so and answer based on your general knowledge."
)


class ChatService:
    def __init__(
        self,
        db: Session,
        openai_client: OpenAI,
        collection: Collection,
    ) -> None:
        self.chat_repo = ChatRepository(db)
        self.session_repo = SessionRepository(db)
        self.db = db
        self.openai_client = openai_client
        self.collection = collection

    def get_history(self, session_id: int, user_id: int) -> ChatHistoryResponse:
        session = self.session_repo.find_by_id_and_user(session_id, user_id)
        if session is None:
            raise NotFoundException(
                message="Session not found",
                detail=f"Session {session_id} not found for this user",
            )
        messages = self.chat_repo.find_by_session(session_id)
        total = self.chat_repo.count_by_session(session_id)
        return ChatHistoryResponse(
            messages=[MessageResponse.model_validate(m) for m in messages],
            session_id=session_id,
            total=total,
        )

    async def stream_chat(
        self, session_id: int, user_id: int, user_message: str
    ) -> AsyncGenerator[str, None]:
        session = self.session_repo.find_by_id_and_user(session_id, user_id)
        if session is None:
            yield _sse_event("error", "Session not found")
            return

        context = self._retrieve_context(user_message)
        history = self.chat_repo.find_by_session(session_id, limit=20)
        system_prompt = session.system_prompt or DEFAULT_SYSTEM_PROMPT
        if context:
            system_prompt += f"\n\nRelevant context:\n{context}"

        messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})
        messages.append({"role": "user", "content": user_message})

        settings = get_settings()
        full_response = ""

        try:
            stream = self.openai_client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE,
                stream=True,
            )
            for chunk in stream:
                delta = chunk.choices[0].delta if chunk.choices else None
                if delta and delta.content:
                    full_response += delta.content
                    yield _sse_event("chunk", delta.content)

            user_msg = ChatMessage(
                session_id=session_id, role="user", content=user_message
            )
            assistant_msg = ChatMessage(
                session_id=session_id, role="assistant", content=full_response
            )
            self.chat_repo.create_pair(user_msg, assistant_msg)

            yield _sse_event("done", full_response)

        except Exception as e:
            logger.exception("OpenAI streaming error for session %d", session_id)
            yield _sse_event("error", str(e))

    def _retrieve_context(self, query: str, top_k: int = 5) -> str:
        total = self.collection.count()
        if total == 0:
            return ""
        results = self.collection.query(
            query_texts=[query],
            n_results=min(top_k, total),
        )
        documents = results.get("documents")
        if not documents or not documents[0]:
            return ""
        return "\n---\n".join(documents[0])


def _sse_event(event_type: str, content: str) -> str:
    return f"data: {json.dumps({'type': event_type, 'content': content})}\n\n"
