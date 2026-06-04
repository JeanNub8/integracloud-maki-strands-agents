"""
Rutas HTTP: health, webhook Twilio y REST v1.
"""

import logging
from typing import Annotated

from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import PlainTextResponse

from api.schemas import (
    ChatRequest,
    ChatResponse,
    MessageEntry,
    SessionHistoryResponse,
)
from service import run_turn, get_session_messages

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/")
@router.get("/health")
def health():
    """Health check."""
    return {"status": "ok", "service": "chatbot"}


# ----- Twilio (WhatsApp) -----

# @router.post("/webhook/twilio", response_class=PlainTextResponse)
# def webhook_twilio(
#     From: Annotated[str, Form(description="Remitente (Twilio: From o WaId)")],
#     Body: Annotated[str, Form(description="Cuerpo del mensaje")],
# ):
#     """
#     Webhook para Twilio / WhatsApp Business API.
#     POST form-urlencoded: From, Body. Respuesta: texto plano.
#     """
#     session_id = (From or "").strip()
#     if not session_id:
#         return PlainTextResponse("Error: From vacío", status_code=400)
#     try:
#         text = run_turn(session_id, (Body or "").strip())
#         return PlainTextResponse(text)
#     except Exception as e:
#         logger.exception("Error en webhook_twilio (run_turn): %s", e)
#         return PlainTextResponse(
#             f"Lo sentimos, no pude procesar tu mensaje. Intenta de nuevo.",
#             status_code=200,
#         )


# ----- REST v1 -----

@router.post("/v1/chat", response_model=ChatResponse)
def chat_v1(body: ChatRequest):
    """Enviar un mensaje y recibir la respuesta. REST estándar JSON."""
    session_id = body.session_id.strip()
    message = body.message.strip()
    try:
        text = run_turn(session_id, message)
    except Exception as e:
        logger.exception("Error en run_turn: %s", e)
        raise HTTPException(
            status_code=503,
            detail=f"Error al procesar el mensaje: {str(e)}",
        ) from e
    return ChatResponse(session_id=session_id, message=text)


@router.get("/v1/sessions/{session_id}", response_model=SessionHistoryResponse)
def get_session_history(session_id: str):
    """Obtener el historial de mensajes de una sesión."""
    messages = get_session_messages(session_id)
    return SessionHistoryResponse(
        session_id=session_id,
        messages=[MessageEntry(role=m["role"], content=m["content"]) for m in messages],
    )
