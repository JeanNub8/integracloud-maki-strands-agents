# Maki — Agente Educativo Integra Cloud (AWS BRIDGE)

Asistente conversacional GenAI para que el profesorado analice el desempeño de sus estudiantes en la metodología Progrentis (Integra Cloud) y resuelva dudas sobre la metodología. Soporta chat de texto libre, no un menú fijo de preguntas.

Backend en FastAPI con Strands Agents y Amazon Bedrock (Claude), base de conocimiento con Amazon Bedrock Knowledge Base sobre S3 Vectors, desplegado en AWS Lambda (serverless, cero costo en idle) con SST (Ion v4). El proyecto deriva del agente BRIDGE OhMyCard, del que se retiró el canal de voz y el flujo de leads.

---

## Cómo funciona (visión general)

```mermaid
flowchart TB
    Prof["Profesor (widget embebido en Progrentis Analitica)"] -->|"POST /v1/chat (session_id, message)"| URL

    subgraph AWS["AWS"]
        URL["Lambda Function URL (HTTPS pública)"] --> API["FastAPI + Mangum (Lambda python3.12)"]
        API --> AG["Agente Strands (Bedrock Claude)"]
        AG --> DDB[("DynamoDB ChatSessions")]
        AG -->|tool| GB["get_boletin (fuente principal)"]
        AG -->|tool| GA["get_avance_detalle (complemento, requiere cookie)"]
        AG -->|tool| RK["retrieve_kb"]
        RK --> KB[("Bedrock Knowledge Base - S3 Vectors")]
        KB -.->|ingest| S3[("S3: corpus Progrentis")]
    end

    GA -->|"GET panel.aspx?handler=obtener-avance-nivel1 (cookie)"| PROG["Progrentis temp.progrentis.net (.NET/DNN -> RDS SQL)"]
    GB -->|"POST boletinjson (Digest)"| PROG
```

El agente recibe el mensaje del profesor y, según haga falta, llama a sus tools: trae el desempeño real del alumno (`get_boletin` como fuente principal, `get_avance_detalle` como complemento) y consulta el conocimiento de Progrentis (`retrieve_kb` sobre S3 Vectors). Con eso, Claude redacta la respuesta. El estado de la conversación se persiste en DynamoDB. El backend corre en AWS Lambda y se expone con una Function URL pública: sin API Gateway ni balanceador, y cero costo cuando no se usa.

## Flujo de una consulta

```mermaid
sequenceDiagram
    participant P as Profesor
    participant A as FastAPI /v1/chat
    participant M as Agente Maki (Strands + Claude)
    participant PR as Progrentis API
    participant KB as KB (S3 Vectors)

    P->>A: "¿Cómo va Elsy en comprensión y qué reforzar?"
    A->>M: run_turn(session_id, message)
    M->>PR: get_boletin(IDAlumno, Usuario, IDDivision, IDGrupo, ...)
    PR-->>M: JSON boletín (notas por unidad, destrezas, insignias)
    M->>KB: retrieve_kb("recomendaciones comprensión MENTOR")
    KB-->>M: fragmentos del corpus
    M-->>A: respuesta redactada (Claude)
    A-->>P: ChatResponse (JSON)
```

## Fuentes de datos

| Fuente | Endpoint | Auth | Qué entrega |
|---|---|---|---|
| Avance detallado (maestra) | `GET /plat/analitica/2026/panel.aspx?handler=obtener-avance-nivel1` | cookie de sesión | Perfil completo: notas por unidad, competencias y logros, funciones ejecutivas, destrezas por área y por destreza (Tipo, Puntos, Desempeño), índices IPD/PEM/NAQ, criterios de evaluación, perfil Bloom, rutinas |
| Boletín chatbot (complemento) | `POST /DesktopModules/analitica/api/chatbot/chatbot/boletinjson` | HTTP Digest (usuario DNN) | Subconjunto: datos generales, avance, ejercicios/rutinas, nota por unidad, insignias, destrezas con porcentaje de avance |
| Jerarquía (enumerar alumnos) | `panel.aspx?handler=notificaciones-obtener-jerarquia` | cookie | Árbol institución, grupos, subgrupos y alumnos (IDs) |
| Base de conocimiento | Bedrock KB (S3 Vectors) | IAM | Corpus oficial de Progrentis (ver abajo) |

Ejemplos reales (institución demo 604) en `data/ejemplos-reales/`.

## Estructura del proyecto

```
.
├── sst.config.ts                  # Entrada SST (app, región, outputs)
├── scripts/build-lambda.ps1       # Empaqueta build/lambda (deps Linux + código) para la Lambda
├── build/requirements-lambda.txt  # Dependencias del paquete Lambda (sin boto3, ya en runtime)
├── infra/                         # Infra como código (SST)
│   ├── database.ts                # DynamoDB ChatSessions
│   ├── secrets.ts                 # sst.Secret: credenciales Progrentis + KB id
│   ├── knowledge.ts               # Bucket S3 del corpus de la KB
│   └── agents-service.ts          # Lambda (aws.lambda.Function) + Function URL + rol Bedrock/DynamoDB + env
└── packages/
    └── functions/src/chatbot/     # Backend FastAPI + Strands
        ├── main.py                # App FastAPI (REST + estáticos)
        ├── config.py              # Settings: Bedrock, DynamoDB, Progrentis, KB
        ├── agent/
        │   ├── factory.py         # build_agent() (Bedrock + tools + memoria)
        │   └── prompts.py         # Prompt de Maki
        ├── api/routes.py          # /health, POST /v1/chat, GET /v1/sessions/{id}
        ├── service/chat.py        # run_turn (estado -> agente -> guardar)
        ├── storage/session.py     # Persistencia en DynamoDB
        └── tools/
            ├── get_avance_detalle.py  # Fuente maestra (obtener-avance-nivel1)
            ├── get_boletin.py         # Complemento (boletinjson)
            └── retrieve_kb.py         # RAG sobre S3 Vectors
```

### Qué hace cada parte y cómo crecer

| Área | Qué hace | Cómo crecer |
|------|----------|-------------|
| infra/ | DynamoDB, Lambda con Function URL pública y rol IAM (Bedrock/DynamoDB), Secrets y bucket del corpus. Sin API Gateway ni balanceador. | Añadir el recurso de la KB, más tablas u otra Function en nuevos `.ts` y referenciarlos en `sst.config.ts`. |
| agent/ | Construye el agente (modelo, tools, prompt, memoria). | Ajustar `prompts.py`, cambiar modelo en `config.py`, añadir tools. |
| api/ | Expone HTTP REST. | Nuevas rutas en `routes.py`; nuevos schemas en `schemas.py`. |
| service/ | Orquesta agente y almacenamiento (run_turn). | Más casos de uso (resumen de sesión, export) en nuevos módulos. |
| storage/ | Lectura/escritura del estado de sesión en DynamoDB. | Cambiar esquema en `session.py` o añadir caché sin tocar las rutas. |
| tools/ | Funciones que el agente puede llamar (datos Progrentis + RAG). | Añadir archivos `@tool` y registrarlos en `tools/__init__.py` (TOOLS). |

## Endpoints (API del backend)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` y `/health` | Health check (`{"status":"ok"}`). |
| POST | `/v1/chat` | Enviar un mensaje y recibir respuesta del agente. |
| GET | `/v1/sessions/{session_id}` | Historial de mensajes de una sesión. |

POST `/v1/chat`:

```jsonc
// request
{ "session_id": "prof-1400333-alumno-4250659", "message": "¿Cómo va Elsy y qué destrezas reforzar?" }
// response
{ "session_id": "prof-1400333-alumno-4250659", "message": "Elsy va en la unidad 3..." }
```

El `session_id` debería identificar al profesor y al alumno en contexto. La estrategia para que la plataforma inyecte `IDAlumno/IDDivision/IDGrupo` al widget (query param o token) se define en la etapa de integración.

## Base de conocimiento (corpus en S3 Vectors)

Se ingesta a un bucket S3 (`ProgrentisKbCorpus`) y se indexa con una Bedrock Knowledge Base (S3 Vectors). Corpus oficial de Progrentis:

- Comportamiento Asistente y Fundamento Progrentis (áreas, consolas PRE/ABC/MENTOR/ELITE/PRO, cuentas P60/P100, Bloom, competencias).
- Interpretación Boletín (reglas de análisis) y Partes de Analítica (IPD, NAQ, colores, índices).
- Catálogo de destrezas (definiciones) y Vinculación Destrezas con área, criterios y competencias.
- Recomendaciones PRE/ABC/MENTOR/ELITE/PRO y Plan Lector y Biblioteca Digital.

Falta solicitar a Integra el catálogo de destrezas completo (la API devuelve nombres que no están en el documento), el documento Interpretación informes y la Vinculación de competencias (llegó vacía).

## Persistencia y estado

El estado del chat vive en DynamoDB (`ChatSessions`): clave `sessionId`, `updatedAt` con TTL y un índice secundario `byUpdated`. Cada turno lee el estado, construye el agente con su historial, ejecuta y vuelve a guardar. La memoria del agente usa una ventana deslizante (Strands `SlidingWindowConversationManager`, configurable con `CHAT_HISTORY_WINDOW_SIZE`).

## Configuración (variables de entorno y secrets)

| Variable | Para qué | Origen en producción |
|---|---|---|
| `AWS_REGION`, `BEDROCK_MODEL_ID` | Región y modelo Claude | env |
| `TABLE_NAME` | Tabla DynamoDB de sesiones | output SST |
| `KNOWLEDGE_BASE_ID` | Bedrock KB (S3 Vectors) | Secret |
| `PROGRENTIS_BASE_URL` | `https://temp.progrentis.net` | env |
| `PROGRENTIS_USER` y `PROGRENTIS_PASS` | Digest para `boletinjson` | Secrets Manager |
| `PROGRENTIS_SESSION_COOKIE` | Sesión para la fuente maestra | Secrets Manager (temporal, hasta tener token de servicio) |

Setear secretos con SST:

```bash
pnpm sst secret set ProgrentisUser "admin@..." --stage dev
pnpm sst secret set ProgrentisPass "..." --stage dev
pnpm sst secret set ProgrentisSessionCookie ".DOTNETNUKE=..." --stage dev
pnpm sst secret set KnowledgeBaseId "XXXXXXXX" --stage dev
```

## Instalación y desarrollo local

```bash
# Requisitos: Node 18+, pnpm, Python 3.12 (para correr el chatbot en local)
pnpm install

# Backend en local (sin desplegar)
cd packages/functions/src/chatbot
pip install -r requirements.txt
export AWS_REGION=us-east-1 TABLE_NAME=<tabla> KNOWLEDGE_BASE_ID=<kb>
export PROGRENTIS_USER=... PROGRENTIS_PASS=... PROGRENTIS_SESSION_COOKIE='...'
uvicorn main:app --reload
# Probar: POST http://localhost:8000/v1/chat { "session_id": "t1", "message": "¿Cómo va Elsy?" }
```

## Despliegue

El paquete de la Lambda (dependencias compiladas para Linux x86_64 + código) se construye con Docker antes del deploy. No se usa el builder de Python de SST porque no empaqueta correctamente en Windows; en su lugar `infra/agents-service.ts` usa un `aws.lambda.Function` nativo que toma el directorio `build/lambda` con `$asset(...)`.

```bash
# 1. Construir el paquete (requiere Docker). Genera build/lambda (~100 MB, zip ~30 MB).
pwsh scripts/build-lambda.ps1

# 2. Desplegar
pnpm sst deploy --stage dev     # entorno de pruebas
pnpm sst deploy --stage prod    # producción (recursos retenidos en removal)
```

Tras el deploy, SST imprime los outputs `TableName`, `KbBucket` y `ServiceUrl` (la Function URL). El health check queda en `ServiceUrl/health` y la API de chat en `ServiceUrl/v1/chat`. La arquitectura es serverless: cero costo cuando no se usa (no hay Fargate, ALB ni NAT).

## Versiones y stack

- Infra: SST Ion v4, AWS Lambda (python3.12) con Function URL, DynamoDB, S3 (S3 Vectors), Secrets Manager. Serverless, cero idle.
- Backend: Python 3.12, FastAPI + Mangum, Strands Agents, Amazon Bedrock (Claude Haiku 4.5 por defecto), boto3, requests.
- RAG: Amazon Bedrock Knowledge Base con índice S3 Vectors.
- UI: el backend sirve una página de chat estática (`static/chat.html`) para pruebas; el widget definitivo a embeber en Progrentis Analítica se define en la etapa de integración.
