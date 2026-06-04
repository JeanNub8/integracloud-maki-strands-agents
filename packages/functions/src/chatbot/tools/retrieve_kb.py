"""
Tool: retrieve_kb
Consulta la base de conocimiento de Progrentis (Amazon Bedrock Knowledge Base sobre
S3 Vectors) para fundamentar las respuestas del agente con contenido oficial:
fundamento de la metodología, catálogo de destrezas, interpretación del boletín,
partes de la analítica y recomendaciones por consola.

Devuelve fragmentos REALES recuperados del corpus, no contenido inventado.
"""

import boto3
from strands import tool

from config import settings

_client = None


def _kb_client():
    global _client
    if _client is None:
        _client = boto3.client(
            "bedrock-agent-runtime", region_name=settings.knowledge_base.region
        )
    return _client


@tool
def retrieve_kb(query: str) -> str:
    """Busca en la base de conocimiento oficial de Progrentis y devuelve los fragmentos
    más relevantes.

    Úsala cuando necesites explicar conceptos de Progrentis (áreas, consolas, niveles,
    tipos de cuenta P60/P100, IPD, NAQ), definir una destreza, interpretar partes del
    boletín o dar recomendaciones por consola (PRE/ABC/MENTOR/ELITE/PRO). Combínala con
    `get_boletin` cuando el profesor pida análisis personalizado de un estudiante.

    Args:
        query: Consulta en lenguaje natural (ej. "definición de la destreza Atención
            sostenida", "cómo se interpreta el IPD", "recomendaciones MENTOR").
    """
    kb = settings.knowledge_base
    if not kb.knowledge_base_id:
        return "Base de conocimiento no configurada (KNOWLEDGE_BASE_ID)."

    try:
        resp = _kb_client().retrieve(
            knowledgeBaseId=kb.knowledge_base_id,
            retrievalQuery={"text": query},
            retrievalConfiguration={
                "vectorSearchConfiguration": {"numberOfResults": kb.num_results}
            },
        )
    except Exception as e:  # noqa: BLE001
        return f"Error consultando la base de conocimiento: {e}"

    chunks = [
        r.get("content", {}).get("text", "")
        for r in resp.get("retrievalResults", [])
        if r.get("content", {}).get("text")
    ]
    if not chunks:
        return "Sin resultados relevantes en la base de conocimiento."
    return "\n\n---\n\n".join(chunks)
