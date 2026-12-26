from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ChatMode(str, Enum):
    college_tutor = "college_tutor"
    campus_helpdesk = "campus_helpdesk"
    business_support = "business_support"
    sales_lead = "sales_lead"


class ChatMessage(BaseModel):
    role: Literal["user", "model"]
    text: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    tenant_id: str = Field(
        min_length=1,
        max_length=128,
        description="College or business identifier for data isolation",
    )
    mode: ChatMode
    message: str = Field(min_length=1, max_length=4000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)
    language: str = Field(default="English", min_length=1, max_length=50)

    @field_validator("tenant_id", "message", "language")
    @classmethod
    def strip_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("must not be blank")
        return stripped


class ChatResponse(BaseModel):
    reply: str
    mode: ChatMode
    sources: list[str] = Field(default_factory=list)


class IngestResponse(BaseModel):
    tenant_id: str
    mode: ChatMode
    filename: str
    chunks_added: int = Field(ge=0)
