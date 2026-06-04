"""
Adaptador AWS Lambda para la app FastAPI (Maki).
Mangum traduce los eventos de Lambda Function URL / API Gateway al protocolo ASGI.
Arquitectura serverless: sin servidor siempre encendido; se paga solo por invocación.
"""

from mangum import Mangum

from main import app

handler = Mangum(app)
