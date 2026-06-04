# Fargate: servidor web con FastAPI + Strands Agents (no Lambda)
FROM python:3.12-slim

# curl necesario para el health check de ECS
RUN apt-get update && apt-get install -y --no-install-recommends curl \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py config.py .
COPY agent/ ./agent/
COPY api/ ./api/
COPY service/ ./service/
COPY storage/ ./storage/
COPY tools/ ./tools/
COPY static/ ./static/

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
