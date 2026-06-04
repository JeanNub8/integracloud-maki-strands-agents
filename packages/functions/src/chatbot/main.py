"""
Punto de entrada del agente Maki (Integra Cloud).
Monta la API REST de texto y la página de prueba estática.
Arranque local: uvicorn main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api import router

PATH_STATIC = "static"

app = FastAPI(
    title="Maki — Agente Educativo Integra Cloud",
    description=(
        "Asistente conversacional GenAI (Strands Agents + Amazon Bedrock) para que el "
        "profesorado analice el desempeño de estudiantes en la metodología Progrentis."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.mount("/static", StaticFiles(directory=PATH_STATIC, html=True), name="static")
