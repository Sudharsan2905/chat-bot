from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime


class SessionCreate(BaseModel):
    title: str = Field(default="New Chat", min_length=1, max_length=255)
    system_prompt: str | None = None


class SessionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    system_prompt: str | None = None


class SessionResponse(BaseModel):
    id: int
    title: str
    user_id: int
    system_prompt: str | None = None
    created_at: datetime
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class SessionListResponse(BaseModel):
    sessions: list[SessionResponse]
    total: int
