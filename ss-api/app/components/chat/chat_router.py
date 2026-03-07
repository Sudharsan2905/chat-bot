from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse, JSONResponse
from sqlalchemy.orm import Session
from app.common.dependencies import get_db, get_current_user
from app.common.response import success_response
from app.components.user.user_model import User
from app.components.chat.chat_service import ChatService
from app.components.chat.chat_schema import ChatRequest

router = APIRouter(prefix="/sessions/{session_id}/chat", tags=["Chat"])


@router.post("")
async def send_message(
    request: Request,
    session_id: int,
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    service = ChatService(
        db=db,
        openai_client=request.app.state.openai_client,
        collection=request.app.state.chroma_collection,
    )
    return StreamingResponse(
        service.stream_chat(session_id, current_user.id, payload.message),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("")
def get_chat_history(
    request: Request,
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JSONResponse:
    service = ChatService(
        db=db,
        openai_client=request.app.state.openai_client,
        collection=request.app.state.chroma_collection,
    )
    history = service.get_history(session_id, current_user.id)
    return success_response(data=history.model_dump(mode="json"), message="Chat history retrieved")
