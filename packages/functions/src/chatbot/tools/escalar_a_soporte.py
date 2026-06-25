"""
Tool: escalar_a_soporte
Envía un correo al equipo de soporte cuando el agente no puede resolver la consulta del
usuario o se presenta uno de los casos de escalamiento. El correo genera automáticamente
un ticket en el sistema de soporte para que un agente humano atienda al usuario.

Usa AWS SES. El remitente (SES_SENDER) y el destino (SUPPORT_EMAIL) se configuran por
variables de entorno. El remitente debe ser una identidad verificada en SES; con la
cuenta fuera del sandbox de SES, el destino puede ser cualquier dirección.
"""

import boto3
from botocore.exceptions import ClientError
from strands import tool

from config import settings


@tool
def escalar_a_soporte(motivo: str, resumen_consulta: str, contexto: str = "") -> str:
    """Escala la conversación al equipo de soporte humano enviando un correo a soporte.
    El correo genera un ticket para que un agente humano atienda al usuario.

    Úsala SOLO cuando se cumpla alguno de estos casos:
    1. El usuario repite la misma pregunta (o una muy similar) por 3ª vez y ya diste tus
       respuestas estándar.
    2. El usuario expresa queja o molestia ("no te entiendo", "tu respuesta no me sirve",
       "quiero hablar con un humano", "pésimo servicio", etc.).
    3. Piden reportes muy a medida o para varios usuarios que no puedes generar
       (p. ej. "necesito un consolidado histórico en Excel de los últimos 3 años").
    4. Reportan fallas técnicas, caídas de red o lentitud de la plataforma
       (p. ej. "la plataforma no carga en los dispositivos", "Progrentis está lento").
    5. Reclamo de puntos/notas, o el usuario afirma que la información que diste es
       incorrecta y no puedes verificarla con tus herramientas.

    Llámala UNA sola vez por situación. Después, informa al usuario, de forma amable, que
    su caso fue enviado a soporte y que un agente lo atenderá. No prometas tiempos.

    Args:
        motivo: Caso/razón del escalamiento en una frase (p. ej. "El usuario solicita
            hablar con un agente humano").
        resumen_consulta: Resumen claro de lo que el usuario necesita o del problema, con
            sus palabras si es posible.
        contexto: Datos útiles para soporte si los hay (p. ej. consola/nivel del alumno,
            código, unidad, o el dato que se reclama). Opcional.
    """
    n = settings.notifications
    if not n.ses_sender or not n.support_email:
        return (
            "No se pudo escalar: el envío de correo a soporte no está configurado "
            "(SES_SENDER / SUPPORT_EMAIL)."
        )

    cuerpo = (
        "Este correo fue generado automáticamente por Maki (asistente de Progrentis) "
        "porque una consulta requiere atención de soporte humano.\n\n"
        f"Motivo del escalamiento:\n{motivo}\n\n"
        f"Resumen de la consulta:\n{resumen_consulta}\n"
    )
    if contexto and contexto.strip():
        cuerpo += f"\nContexto adicional:\n{contexto}\n"
    cuerpo += "\n---\nMaki - Integra Cloud"

    asunto = f"[Maki] Escalamiento a soporte - {motivo}"[:200]

    try:
        ses = boto3.client("ses", region_name=n.region)
        ses.send_email(
            Source=n.ses_sender,
            Destination={"ToAddresses": [n.support_email]},
            Message={
                "Subject": {"Data": asunto, "Charset": "UTF-8"},
                "Body": {"Text": {"Data": cuerpo, "Charset": "UTF-8"}},
            },
        )
    except ClientError as e:
        msg = e.response.get("Error", {}).get("Message", str(e))
        return f"No se pudo enviar el correo a soporte: {msg}"
    except Exception as e:  # noqa: BLE001
        return f"No se pudo enviar el correo a soporte: {e}"

    return (
        f"Correo enviado a soporte ({n.support_email}). Se generará un ticket y un "
        "agente humano atenderá el caso."
    )
