"""
Persistencia de sesiones de chat.
Implementación DynamoDB; se puede sustituir por otro backend sin cambiar la API.
"""

import json
import time
from typing import Any

import boto3
from botocore.exceptions import ClientError

from config import settings


def _table():
    """Tabla DynamoDB (lazy)."""
    if not settings.table_name:
        return None
    return boto3.resource("dynamodb").Table(settings.table_name)


def get_state(session_id: str) -> dict | None:
    """
    Recupera el estado de una sesión.
    Returns:
        Dict con 'messages' y 'system_prompt', o None si no existe.
    """
    table = _table()
    if not table:
        return None
    try:
        r = table.get_item(Key={"sessionId": session_id})
        item = r.get("Item")
        if not item or "state" not in item:
            return None
        return json.loads(item["state"])
    except ClientError:
        return None


def save_state(session_id: str, state: dict[str, Any]) -> None:
    """
    Guarda el estado de una sesión.
    state debe contener al menos 'messages' y 'system_prompt'.
    """
    table = _table()
    if not table:
        return
    try:
        table.put_item(
            Item={
                "sessionId": session_id,
                "state": json.dumps(state),
                "updatedAt": int(time.time()),
            }
        )
    except ClientError as e:
        print(f"Error saving session to DynamoDB: {e}")
