"""
Configuración centralizada del agente Maki.
Toda la lectura de entorno y constantes en un solo lugar.
"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ModelConfig:
    """Parámetros del modelo Bedrock (chat texto)."""

    model_id: str
    temperature: float
    top_p: float
    streaming: bool
    region: str

    @classmethod
    def default(cls) -> "ModelConfig":
        return cls(
            model_id=os.getenv("BEDROCK_MODEL_ID", "us.anthropic.claude-haiku-4-5-20251001-v1:0"),
            temperature=float(os.getenv("BEDROCK_TEMPERATURE", "0.3")),
            top_p=float(os.getenv("BEDROCK_TOP_P", "0.9")),
            streaming=False,
            region=os.getenv("AWS_REGION", "us-east-1"),
        )


@dataclass(frozen=True)
class ConversationConfig:
    """Historial del agente (Strands sliding window)."""

    window_size: int
    per_turn: bool

    @classmethod
    def default(cls) -> "ConversationConfig":
        return cls(
            window_size=int(os.getenv("CHAT_HISTORY_WINDOW_SIZE", "24")),
            per_turn=os.getenv("CHAT_HISTORY_PER_TURN", "true").strip().lower()
            in ("1", "true", "yes", "on"),
        )


@dataclass(frozen=True)
class ProgrentisConfig:
    """Acceso al API de Progrentis (boletinjson y panel de Analítica).

    Dos mecanismos de autenticación distintos en la plataforma actual:
    - boletinjson  -> HTTP Digest (usuario/clave DNN).            PROGRENTIS_USER / PROGRENTIS_PASS
    - obtener-avance-nivel1 (panel.aspx) -> sesión forms (cookie). PROGRENTIS_SESSION_COOKIE

    En producción ambos secretos viven en AWS Secrets Manager y se inyectan como variables
    de entorno. NUNCA hardcodear credenciales ni cookies en el código.
    (Pendiente con Integra: exponer la fuente maestra con un token de servicio estable.)
    """

    base_url: str
    user: str
    password: str
    session_cookie: str
    boletin_path: str
    avance_path: str

    @classmethod
    def default(cls) -> "ProgrentisConfig":
        return cls(
            base_url=os.getenv("PROGRENTIS_BASE_URL", "https://temp.progrentis.net"),
            user=os.getenv("PROGRENTIS_USER", ""),
            password=os.getenv("PROGRENTIS_PASS", ""),
            session_cookie=os.getenv("PROGRENTIS_SESSION_COOKIE", "").strip(),
            boletin_path=os.getenv(
                "PROGRENTIS_BOLETIN_PATH",
                "/DesktopModules/analitica/api/chatbot/chatbot/boletinjson",
            ),
            avance_path=os.getenv(
                "PROGRENTIS_AVANCE_PATH",
                "/plat/analitica/2026/panel.aspx",
            ),
        )


@dataclass(frozen=True)
class KnowledgeBaseConfig:
    """Bedrock Knowledge Base sobre S3 Vectors (corpus Progrentis)."""

    knowledge_base_id: str
    region: str
    num_results: int

    @classmethod
    def default(cls) -> "KnowledgeBaseConfig":
        return cls(
            knowledge_base_id=os.getenv("KNOWLEDGE_BASE_ID", "").strip(),
            region=os.getenv("AWS_REGION", "us-east-1"),
            num_results=int(os.getenv("KB_NUM_RESULTS", "5")),
        )


@dataclass(frozen=True)
class Settings:
    """Configuración de la aplicación."""

    table_name: str
    model: ModelConfig
    conversation: ConversationConfig
    progrentis: ProgrentisConfig
    knowledge_base: KnowledgeBaseConfig

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            table_name=os.getenv("TABLE_NAME", ""),
            model=ModelConfig.default(),
            conversation=ConversationConfig.default(),
            progrentis=ProgrentisConfig.default(),
            knowledge_base=KnowledgeBaseConfig.default(),
        )


# Instancia global para inyección en el resto del código
settings = Settings.from_env()
