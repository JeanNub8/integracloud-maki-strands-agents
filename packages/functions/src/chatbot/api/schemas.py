"""
Esquemas Pydantic para la API.
"""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Cuerpo de POST /v1/chat."""

    session_id: str = Field(..., min_length=1, description="Identificador de sesión")
    message: str = Field(..., min_length=1, description="Mensaje del usuario")


class ChatResponse(BaseModel):
    """Respuesta de POST /v1/chat."""

    session_id: str
    message: str


class MessageEntry(BaseModel):
    """Un mensaje en el historial."""

    role: str
    content: str


class SessionHistoryResponse(BaseModel):
    """Respuesta de GET /v1/sessions/{session_id}."""

    session_id: str
    messages: list[MessageEntry]
