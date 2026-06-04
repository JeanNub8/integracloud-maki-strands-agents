"""
Tool: get_avance_detalle  (FUENTE MAESTRA)
Obtiene el perfil COMPLETO de desempeño de un estudiante desde el handler
`obtener-avance-nivel1` del panel de Analítica de Progrentis. En una sola llamada trae:
datos del alumno, notas por unidad, competencias (con logro textual y categoría),
funciones ejecutivas, destrezas por área y por destreza (IDDestreza/Tipo/Puntos/Desempeño),
índices IPD/PEM/NAQ (inicial/actual/mejora/meta + escala), perfil Bloom, criterios de
evaluación (estándares de ley) y rutinas de comprensión/resolución.

Autenticación: este endpoint vive en una página protegida por SESIÓN (forms auth de DNN),
no por Digest. Requiere la cookie de sesión (PROGRENTIS_SESSION_COOKIE). En producción,
acordar con Integra un token de servicio estable o ejecutar con una sesión de servicio
renovable. Nunca hardcodear la cookie.

Devuelve datos REALES; no fabrica información.
"""

import json

import requests
from strands import tool

from config import settings


@tool
def get_avance_detalle(
    id_alumno: int,
    id_division: int,
    id_grupo: int,
    ciclo: int = 2026,
    tipo_vista: str = "Global",
) -> str:
    """Obtiene el perfil COMPLETO de desempeño REAL de un estudiante de Progrentis
    (fuente maestra). Úsala como fuente principal para cualquier análisis de desempeño:
    notas por unidad, competencias y sus logros, funciones ejecutivas, destrezas por área,
    índices IPD/NAQ, criterios de evaluación de ley y perfil Bloom.

    Notas de interpretación:
    - `TipoCuenta` "p60" no trabaja Resolución ni Pensamiento Computacional; "p100" sí.
    - `IndicesIpd[0]`: IndiceInicial vs IndiceActual y IndiceMejora (%) miden el progreso.
    - `DestrezasAlumno[]`: cada destreza trae `Tipo` (área: ATEN/INVD/COMP/RESL/PENS) y
      `Desempenio` (0-100). Las filas con `Cabecera=1` son los encabezados de área.
    - Calcula tú los promedios desde los datos por unidad/destreza; no asumas agregados.

    Args:
        id_alumno: ID del alumno (IDAlumno).
        id_division: ID del grupo padre (en la jerarquía, el "grupo"; va como IDDivision).
        id_grupo: ID del subgrupo/clase (va como IDGrupo).
        ciclo: Año/ciclo escolar (por defecto 2026).
        tipo_vista: Vista del reporte (por defecto "Global").
    """
    p = settings.progrentis
    if not p.session_cookie:
        return json.dumps(
            {"error": "Sesión de Progrentis no configurada (PROGRENTIS_SESSION_COOKIE)."}
        )

    params = {
        "handler": "obtener-avance-nivel1",
        "TipoVista": tipo_vista,
        "Ciclo": ciclo,
        "IDDivision": id_division,
        "IDGrupo": id_grupo,
        "IDAlumno": id_alumno,
        "datos_extra": "institucion,grupo,subgrupo",
    }
    try:
        resp = requests.get(
            p.base_url + p.avance_path,
            params=params,
            headers={
                "Cookie": p.session_cookie,
                "Accept": "application/json, text/plain, */*",
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as e:
        return json.dumps({"error": f"No se pudo obtener el avance detallado: {e}"})
