# Build from the repository root: the image also carries the challenge schema,
# the challenges, and the migrations.
FROM python:3.12.16-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY backend/requirements.lock ./
RUN pip install --no-cache-dir --require-hashes -r requirements.lock

COPY backend/hackin_api ./hackin_api
COPY challenge-schema/hackin_challenges ./hackin_challenges
COPY challenges ./challenges
COPY database ./database
ENV PYTHONPATH=/app

USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "hackin_api.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--ws-max-size", "65536"]
