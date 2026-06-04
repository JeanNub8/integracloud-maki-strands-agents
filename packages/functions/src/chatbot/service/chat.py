"""
Caso de uso: procesar un mensaje y persistir la sesión.
Une agente y almacenamiento sin que las rutas conozcan los detalles.
"""

from agent import build_agent, agent_state_to_dict, extract_reply_text
from storage import get_state, save_state


def run_turn(session_id: str, user_message: str) -> str:
    """
    Recupera o crea el agente para la sesión, ejecuta el turno, persiste y devuelve el texto de respuesta.
    """
    state = get_state(session_id)
    if state:
        agent = build_agent(
            messages=state.get("messages", []),
            system_prompt=state.get("system_prompt"),
        )
    else:
        agent = build_agent()

    result = agent(user_message)
    save_state(session_id, agent_state_to_dict(agent))
    return extract_reply_text(result)


def get_session_messages(session_id: str) -> list[dict]:
    """
    Devuelve la lista de mensajes de la sesión en formato simplificado.
    """
    state = get_state(session_id)
    if not state:
        return []
    messages_raw = state.get("messages", [])
    out = []
    for m in messages_raw:
        if not isinstance(m, dict):
            continue
        role = m.get("role", "unknown")
        content = m.get("content")
        if isinstance(content, list) and content and isinstance(content[0], dict):
            content = content[0].get("text", "")
        elif not isinstance(content, str):
            content = str(content) if content else ""
        out.append({"role": role, "content": content})
    return out
