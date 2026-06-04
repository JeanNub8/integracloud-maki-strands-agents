"""
Herramientas del agente Maki (Strands).
Registrar aquí todas las tools para mantener un único punto de entrada.
"""

from strands_tools import current_time, calculator

from .get_avance_detalle import get_avance_detalle
from .get_boletin import get_boletin
from .retrieve_kb import retrieve_kb

# Lista de tools inyectada en el agente
TOOLS = [current_time, calculator, get_avance_detalle, get_boletin, retrieve_kb]

__all__ = [
    "TOOLS",
    "current_time",
    "calculator",
    "get_avance_detalle",
    "get_boletin",
    "retrieve_kb",
]
