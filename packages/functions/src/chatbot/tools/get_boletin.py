"""
Tool: get_boletin
Obtiene el boletín de desempeño REAL de un estudiante de Progrentis llamando al
endpoint `boletinjson` del módulo Analítica (DotNetNuke) con autenticación HTTP Digest.

Importante:
- Devuelve datos REALES del API. No fabrica información.
- En producción, el contexto del estudiante (IDAlumno, IDGrupo, etc.) lo inyecta la
  plataforma cuando el agente se embebe en el perfil del alumno. Aquí se exponen como
  parámetros para poder probar de forma autónoma.
- Credenciales: variables de entorno PROGRENTIS_USER / PROGRENTIS_PASS
  (en producción provienen de AWS Secrets Manager). Nunca hardcodear.
"""

import json

import requests
from requests.auth import HTTPBasicAuth
from strands import tool

from config import settings


@tool
def get_boletin(
    id_alumno: int,
    usuario: str,
    id_division: int,
    id_grupo: int,
    id_institucion: int,
    id_user: int,
    ciclo: int = 2026,
    producto: str = "",
    tipo_cuenta: str = "p60INDV",
    codigo: str = "",
    grupo: str = "",
    familia_producto: str = "",
) -> str:
    """Obtiene el boletín REAL de desempeño de un estudiante de Progrentis.

    Úsala cuando el profesor pregunte por el desempeño, notas, unidades, insignias o
    destrezas de un estudiante concreto. Devuelve un JSON con: datos_generales, avance,
    desempeño (ejercicios/rutinas), nota_por_unidad (distribución por unidad 1-20),
    insignias y avance_de_destrezas (nota 0-10 + % de avance por destreza).

    Notas de interpretación (aplícalas al analizar la respuesta):
    - En `datos_generales`, `sub_grupo` es el NIVEL/consola real (ej. "MENTOR 1") y
      `nivel` trae en realidad el código del estudiante (etiquetas invertidas en el API).
    - El campo `promedio` agregado puede no seguir la regla pedagógica: calcula tú los
      promedios desde `nota_por_unidad.distribucion` (solo unidades trabajadas, incluyendo
      los 0 intermedios hasta la última unidad con nota).

    Args:
        id_alumno: ID del alumno (IDAlumno).
        usuario: Usuario Progrentis del alumno (ej. "sop26.3889").
        id_division: ID de la división/grado (IDDivision).
        id_grupo: ID del grupo/clase (IDGrupo).
        id_institucion: ID de la institución (IDInstitucion).
        id_user: ID del usuario logueado / profesor (IDUser).
        ciclo: Año/ciclo escolar (por defecto 2026).
        producto: Consola+nivel (ej. "Mentor 1").
        tipo_cuenta: Tipo de cuenta ("p60INDV" o "p100INDV").
        codigo: Código/alias del alumno.
        grupo: Nombre del grupo.
        familia_producto: Familia de consola (ej. "mentor").
    """
    p = settings.progrentis
    if not p.user or not p.password:
        return json.dumps(
            {"error": "Credenciales de Progrentis no configuradas (PROGRENTIS_USER/PASS)."}
        )

    payload = {
        "IDAlumno": id_alumno,
        "Usuario": usuario,
        "Ciclo": ciclo,
        "IDDivision": id_division,
        "IDGrupo": id_grupo,
        "IDUser": id_user,
        "IDInstitucion": id_institucion,
        "UnidadAlumno": 0,
        "UnidadPromedioDesde": 1,
        "IDProducto": 0,
        "TipoIndice": "IPD",
        "TipoCuenta": tipo_cuenta,
        "IDLeccion": 0,
        "Grupo": grupo,
        "Codigo": codigo,
        "Producto": producto,
        "IDIdioma": 1,
        "ProgramaCompleto": 0,
        "familia_producto": familia_producto,
        "NombreUsuarioLogueado": p.user,
    }

    try:
        resp = requests.post(
            p.base_url + p.boletin_path,
            json=payload,
            auth=HTTPBasicAuth(p.user, p.password),
            headers={"Content-Type": "application/json"},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as e:
        return json.dumps({"error": f"No se pudo obtener el boletín: {e}"})
