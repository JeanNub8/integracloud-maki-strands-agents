"""
Construcción del agente Strands y ejecución de turnos.
Desacopla modelo, tools y persistencia.
"""

from strands import Agent
from strands.agent.conversation_manager import SlidingWindowConversationManager
from strands.models import BedrockModel

from config import settings
from tools import TOOLS

from .prompts import DEFAULT_SYSTEM_PROMPT


def _create_bedrock_model() -> BedrockModel:
    """Crea el cliente del modelo según config.
    Solo se pasa temperature: Bedrock Converse no permite temperature y top_p a la vez en este modelo.
    """
    c = settings.model
    return BedrockModel(
        model_id=c.model_id,
        temperature=c.temperature,
        streaming=c.streaming,
        region_name=c.region,
        # Evita MaxTokensReachedException cuando la respuesta (p. ej. con tools) es larga.
        max_tokens=8192,
    )


def build_agent(
    *,
    messages: list | None = None,
    system_prompt: str | None = None,
) -> Agent:
    """Construye un agente con el modelo y tools configurados."""
    model = _create_bedrock_model()
    c = settings.conversation
    conversation_manager = SlidingWindowConversationManager(
        window_size=c.window_size,
        should_truncate_results=True,
        per_turn=c.per_turn,
    )
    return Agent(
        model=model,
        messages=messages or [],
        system_prompt=system_prompt or DEFAULT_SYSTEM_PROMPT,
        tools=TOOLS,
        conversation_manager=conversation_manager,
    )


def agent_state_to_dict(agent: Agent) -> dict:
    """Extrae el estado persistible del agente."""
    return {
        "messages": agent.messages,
        "system_prompt": agent.system_prompt,
    }


def extract_reply_text(result) -> str:
    """Obtiene el texto de respuesta del resultado del agente."""
    content = result.message.get("content") or []
    if not content or not isinstance(content, list):
        return "No pude generar una respuesta."
    block = content[0]
    if isinstance(block, dict) and "text" in block:
        return block["text"]
    return "No pude generar una respuesta."
